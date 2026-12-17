"""python -m pipeline.make_episode episodes/queue/ep001-x.json [...]  →  out/<id>.mp4 + out/<id>.txt

Steps: check → voices → timeline → audio mix → animation render → final mux.
Use --props-only to stop after writing the timeline (handy for previewing in Remotion Studio).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import soundfile as sf

from .episode import load_characters, load_episode, validate_episode
from .mix import mix_audio
from .music import pick_music
from .paths import OUT, RENDERER
from .posttext import posting_pack
from .timeline import build_timeline
from .voice import SR, synthesize_line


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


def make(path: Path, props_only: bool = False) -> Path:
    characters = load_characters()
    ep = load_episode(path)
    errors = validate_episode(ep, characters)
    if errors:
        raise SystemExit(f"{path} has problems:\n  - " + "\n  - ".join(errors))
    work = OUT / ep["id"]
    work.mkdir(parents=True, exist_ok=True)

    print(f"[1/5] voices for {ep['id']} ({len(ep['lines'])} lines)", flush=True)
    clips = []
    for line in ep["lines"]:
        ch = characters[line["speaker"]]
        audio, _ = synthesize_line(line["text"], ch["voice"], ch.get("speed", 1.0))
        clips.append(audio)

    print("[2/5] timeline", flush=True)
    tl = build_timeline(ep, characters, clips, SR)
    if tl["audio"]["totalSeconds"] > 60:
        raise SystemExit(f"{ep['id']} is {tl['audio']['totalSeconds']:.1f}s — over the 60 s limit; shorten the lines")
    props = work / "props.json"
    props.write_text(json.dumps(tl), encoding="utf-8")
    (RENDERER / "public").mkdir(exist_ok=True)
    shutil.copy(props, RENDERER / "public" / "props.json")
    if props_only:
        print(f"  timeline written: {props}")
        return props

    print("[3/5] audio mix", flush=True)
    music = pick_music(ep.get("music", "chill"), ep["id"], tl["audio"]["totalSeconds"], SR)
    mix = mix_audio(clips, tl["audio"]["starts"], tl["audio"]["totalSeconds"], music, SR)
    sf.write(work / "mix.wav", mix, SR)

    print("[4/5] animation render", flush=True)
    video = work / "video.mp4"
    cmd = ["npx", "remotion", "render", "src/index.ts", "Episode", str(video), f"--props={props}", "--muted"]
    if os.environ.get("REMOTION_BROWSER"):
        cmd.append(f"--browser-executable={os.environ['REMOTION_BROWSER']}")
    if os.environ.get("REMOTION_GL"):
        cmd.append(f"--gl={os.environ['REMOTION_GL']}")
    if os.environ.get("REMOTION_CONCURRENCY"):
        cmd.append(f"--concurrency={os.environ['REMOTION_CONCURRENCY']}")
    run(cmd, cwd=RENDERER)

    print("[5/5] final mux + loudness", flush=True)
    final = OUT / f"{ep['id']}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(work / "mix.wav"),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-af", loudnorm_filter(work / "mix.wav"), "-ar", "48000", "-ac", "2",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)])
    (OUT / f"{ep['id']}.txt").write_text(posting_pack(ep), encoding="utf-8")
    print(f"✓ {final}", flush=True)
    return final


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("episodes", nargs="+", type=Path)
    ap.add_argument("--props-only", action="store_true")
    args = ap.parse_args(argv)
    for p in args.episodes:
        make(p, props_only=args.props_only)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
