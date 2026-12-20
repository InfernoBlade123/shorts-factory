"""python -m pipeline.make_episode episodes/queue/ep001-x.json [...]  →  out/<id>.mp4 + out/<id>.txt

Steps: check → narration (Kokoro) → word times → shots (auto-director) → engine build → audio mix
       → 3D render (Remotion + Three.js, 720x1280) → upscale to 1080x1920 + loudness.
Use --board to stop after the shots and render one still per shot (a storyboard) instead of the video.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import soundfile as sf

from . import align
from .director import direct, script_of
from .episode import check_cast, load_episode, load_show, validate_episode
from .music import user_track
from .narrate import narrate
from .paths import ENGINE, OUT, RECORDINGS, SFX
from .cover import make_cover
from .posttext import posting_pack
from .voice import SR


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print("  $", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def loudnorm_filter(wav: Path, target: float = -14.0) -> str:
    """Two-pass loudness normalisation: measure first, then correct precisely."""
    base = f"loudnorm=I={target}:TP=-1.5:LRA=11"
    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", base + ":print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True)
    try:
        m = json.loads(res.stderr[res.stderr.rindex("{"):res.stderr.rindex("}") + 1])
        return (f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    except (ValueError, KeyError):
        return base


# the engine reads REMOTION_* variables when Remotion bundles it (engine/src/engine/core/quality.ts):
# ambient occlusion on a half-size grid looks the same and halves software render time
os.environ.setdefault("REMOTION_AO_SCALE", "0.5")


def remotion_flags(concurrency: int | None = None) -> list[str]:
    flags = ["--timeout=900000"]  # a motion-blurred frame is drawn 8 times; software GL can take minutes
    if os.environ.get("REMOTION_BROWSER"):
        flags.append(f"--browser-executable={os.environ['REMOTION_BROWSER']}")
    if os.environ.get("REMOTION_GL"):
        flags.append(f"--gl={os.environ['REMOTION_GL']}")
    flags.append(f"--concurrency={concurrency or os.environ.get('REMOTION_CONCURRENCY') or os.cpu_count() or 2}")
    return flags


def video_rate(seconds: float, limit_mb: float = 60, audio_kbps: int = 160) -> list[str]:
    """cap the picture's bitrate so the whole file stays under TikTok's 64 MB upload limit (with margin)"""
    kbps = min(3500, int(limit_mb * 8000 / seconds) - audio_kbps - 100)
    return ["-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k"]


def render_props(project: Path) -> str:
    """the props file for the render: final.json, with the engine's supersampling factor taken from RENDER_SCALE when
    set. 2 (the engine default) draws every frame at twice the size and shrinks it: the sharpest. 1 draws at 720x1280,
    about 3x faster in software GL and nearly identical once upscaled; GitHub's machines use it (produce.yml)."""
    scale = os.environ.get("RENDER_SCALE")
    if not scale:
        return f"projects/{project.name}/final.json"
    final = json.loads((project / "final.json").read_text(encoding="utf-8"))
    final["scale"] = float(scale)
    (project / "final-render.json").write_text(json.dumps(final), encoding="utf-8")
    return f"projects/{project.name}/final-render.json"


def frame_count(project: Path) -> int:
    final = json.loads((project / "final.json").read_text(encoding="utf-8"))
    return sum(s["frames"] for s in final["shots"]["shots"])


def _rendered(log: Path) -> int:
    hits = re.findall(r"Rendered (\d+)/\d+", log.read_text(errors="replace")) if log.exists() else []
    return int(hits[-1]) if hits else 0


def render_video(project: Path, video: Path, work: Path) -> None:
    """One browser draws every frame in a single software-GPU process, which keeps about one core busy however many
    tabs it opens. So the frames are split into one range per core, each range is rendered by its own browser,
    and the pieces are joined without re-encoding. RENDER_PARTS overrides the number of pieces."""
    total = frame_count(project)
    n = int(os.environ.get("RENDER_PARTS") or os.cpu_count() or 2)
    n = max(1, min(n, total // 150))
    bundle = work / "bundle"
    shutil.rmtree(bundle, ignore_errors=True)
    run(["npx", "remotion", "bundle", "src/index.ts", "--out-dir", str(bundle)], cwd=ENGINE)
    edges = [round(total * k / n) for k in range(n + 1)]
    props = render_props(project)
    jobs = []
    for k in range(n):
        out, log = work / f"part{k}.mp4", work / f"part{k}.log"
        cmd = ["npx", "remotion", "render", str(bundle), "Final", str(out), f"--props={props}",
               f"--frames={edges[k]}-{edges[k + 1] - 1}", "--muted", "--crf=16", *remotion_flags(1)]
        if k == 0:
            print("  $", " ".join(cmd), f"  (and {n - 1} more ranges in parallel)" if n > 1 else "", flush=True)
        with open(log, "w") as fh:
            jobs.append((subprocess.Popen(cmd, cwd=ENGINE, stdout=fh, stderr=subprocess.STDOUT), log, out))
    start, last = time.time(), 0.0
    while any(p.poll() is None for p, _, _ in jobs):
        failed = [(p, log) for p, log, _ in jobs if p.poll() not in (None, 0)]
        if failed:
            for p, _, _ in jobs:
                p.kill()
            p, log = failed[0]
            print("\n".join(log.read_text(errors="replace").replace("\r", "\n").splitlines()[-40:]), flush=True)
            raise subprocess.CalledProcessError(p.returncode, p.args)
        if time.time() - last >= 120:
            last = time.time()
            done = sum(_rendered(log) for _, log, _ in jobs)
            print(f"  rendered {done}/{total} frames in {(last - start) / 60:.0f} min", flush=True)
        time.sleep(5)
    for p, log, _ in jobs:
        if p.returncode:
            print("\n".join(log.read_text(errors="replace").replace("\r", "\n").splitlines()[-40:]), flush=True)
            raise subprocess.CalledProcessError(p.returncode, p.args)
    print(f"  rendered {total} frames in {(time.time() - start) / 60:.1f} min ({n} browsers)", flush=True)
    join_parts([out for _, _, out in jobs], video, total)
    for _, log, out in jobs:
        out.unlink()
        log.unlink()
    shutil.rmtree(bundle, ignore_errors=True)


def join_parts(parts: list[Path], video: Path, total: int) -> None:
    """join same-format videos end to end without re-encoding, and check no frame was lost"""
    listing = video.with_name("parts.txt")
    listing.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(video)])
    listing.unlink()
    got = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                          "stream=nb_read_packets", "-of", "default=nw=1:nk=1", str(video)], capture_output=True, text=True)
    if got.stdout.strip() != str(total):
        raise RuntimeError(f"joined video has {got.stdout.strip()} frames, expected {total}")


# a phone recording: rumble off, gentle noise reduction, silence trimmed at the start (the script starts at once)
RECORDING_CLEANUP = "highpass=f=70,afftdn=nf=-28,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08"
RECORDING_TYPES = (".wav", ".m4a", ".mp3", ".flac", ".ogg")


def pick_voice(ep: dict, show: dict) -> str:
    """the episode's own "voice", else one from show.json "voices" (the same one every time for an episode id)"""
    if ep.get("voice"):
        return ep["voice"]
    pool = show.get("voices") or [show["voice"]]
    return pool[int(hashlib.sha1(ep["id"].encode()).hexdigest(), 16) % len(pool)]


def recording_for(episode_id: str, folder: Path = RECORDINGS) -> Path | None:
    """the owner's own narration for this episode, if they recorded one (episodes/voice/<id>.<ext>)"""
    return next((folder / f"{episode_id}{ext}" for ext in RECORDING_TYPES if (folder / f"{episode_id}{ext}").exists()), None)


def prepare(path: Path) -> tuple[dict, Path, Path]:
    """everything up to the engine's final.json; returns (episode, work dir, engine project dir)"""
    show = load_show()
    ep = load_episode(path)
    work = OUT / ep["id"]
    errors = validate_episode(ep) or check_cast(ep["cast"], work)
    if errors:
        raise SystemExit(f"{path} has problems:\n  - " + "\n  - ".join(errors))
    work.mkdir(parents=True, exist_ok=True)
    project = ENGINE / "projects" / ep["id"]
    project.mkdir(parents=True, exist_ok=True)

    script = script_of(ep)
    wav = work / "narration.wav"
    recording = recording_for(ep["id"])
    if recording:  # the owner's own voice: cleaned up, then timed by whisper
        print(f"[1/6] narration for {ep['id']}: recording {recording.name}", flush=True)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(recording), "-af", RECORDING_CLEANUP, "-ac", "1", "-ar", "48000", str(wav)])
        print("[2/6] word times", flush=True)
        words, source = align.from_recording(wav, script, work), "whisper (recording)"
    else:
        voice, speed = pick_voice(ep, show), ep.get("speed", show["speed"])
        print(f"[1/6] narration for {ep['id']} ({voice} at {speed}x)", flush=True)
        audio, words = narrate(script, voice, speed)
        sf.write(wav, audio, SR)
        print("[2/6] word times", flush=True)
        words, source = align.refine(wav, script, words, work) if os.environ.get("ALIGN") == "whisper" else (words, "estimate")
    if words["speech_end"] > show["max_seconds"]:
        raise SystemExit(f"{ep['id']} runs {words['speech_end']:.0f} s, over the {show['max_seconds']} s limit; shorten it")
    print(f"  {len(words['words'])} words from {source}; speech ends at {words['speech_end']:.2f} s", flush=True)
    (project / "words.json").write_text(json.dumps(words, indent=1), encoding="utf-8")
    (work / "script.txt").write_text(script, encoding="utf-8")

    print("[3/6] shots", flush=True)
    story = direct(ep, words["words"], str(SFX), f"audio/{ep['id']}.wav", pace=show.get("shot_seconds", 1.0),
                   captions=show.get("captions", "phrase"))
    (project / "story.json").write_text(json.dumps(story, indent=1), encoding="utf-8")
    (project / "cast.json").write_text(json.dumps(ep["cast"], indent=1), encoding="utf-8")
    run(["npx", "tsx", "scripts/build-video.ts", f"projects/{ep['id']}"], cwd=ENGINE)
    return ep, work, project


def board(path: Path) -> Path:
    """one still per shot, laid out on a sheet: a cheap look at the staging before the long render"""
    ep, work, project = prepare(path)
    run(["npx", "tsx", "scripts/storyboard.ts", f"projects/{ep['id']}"], cwd=ENGINE)
    frames = work / "board"
    shutil.rmtree(frames, ignore_errors=True)
    run(["npx", "remotion", "render", "src/index.ts", "Final", str(frames), "--sequence", "--image-format=jpeg",
         f"--props=projects/{ep['id']}/storyboard.json", "--scale=0.5", *remotion_flags()], cwd=ENGINE)
    sheet = work / "board.jpg"
    run([sys.executable, "scripts/board_sheet.py", f"projects/{ep['id']}", str(frames), str(sheet)], cwd=ENGINE)
    print(f"✓ {sheet}", flush=True)
    return sheet


def make(path: Path) -> Path:
    show = load_show()
    ep, work, project = prepare(path)

    print("[4/6] audio mix", flush=True)
    mixed = ENGINE / "public" / "audio" / f"{ep['id']}.wav"
    mixed.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "scripts/mix_audio.py", str(work / "narration.wav"), str(project / "words.json"),
           str(mixed), "--sounds", str(project / "sounds.json"), "--sfx-dir", "sfx"]
    mood = ep.get("music", show.get("music", "pad"))   # no mood in the episode → the show's default
    track = user_track(mood, ep["id"]) if mood not in ("pad", "none") else None
    if track:
        cmd += ["--music", str(track)]
    # the synthesised pad is a stand-in, so it sits lower than a real track (show.json pad_bed_db)
    bed = 200 if mood == "none" else show.get("music_bed_db", 7) if track else show.get("pad_bed_db", 11)
    cmd += ["--bed-db", str(bed), "--duck-db", str(show.get("duck_db", 4)), "--voice-fx", show.get("voice_fx", "clean")]
    run(cmd, cwd=ENGINE)

    print("[5/6] 3D render", flush=True)
    video = work / "video.mp4"
    render_video(project, video, work)

    print("[6/6] upscale to 1080x1920 + loudness", flush=True)
    final = OUT / f"{ep['id']}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(mixed),
         "-map", "0:v:0", "-map", "1:a:0", "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-crf", "21", *video_rate(frame_count(project) / 30),
         "-af", loudnorm_filter(mixed), "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", str(final)])
    (OUT / f"{ep['id']}.txt").write_text(posting_pack(ep), encoding="utf-8")
    try:  # a missing cover never costs the episode
        make_cover(ep)
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"  cover skipped: {exc}", flush=True)
    mb = final.stat().st_size / 1e6
    print(f"✓ {final} ({mb:.1f} MB)", flush=True)
    return final


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("episodes", nargs="+", type=Path)
    ap.add_argument("--board", action="store_true", help="render a storyboard sheet instead of the video")
    args = ap.parse_args(argv)
    for p in args.episodes:
        board(p) if args.board else make(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
