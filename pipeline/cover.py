"""Cover image for an episode: one frame drawn again without captions (1080x1920), with optional big text on top.

The episode's posts.cover picks the moment ({"at": seconds, "text": "...", "y": 0.18}); otherwise show/covers.json
gives the text ({"<id>": "TEXT"} or {"<id>": {"text", "at", "y"}}), drawn over the opening moment. Keeping cover text
out of the episode file means changing it never forces the video to be rendered again. The finished mp4 has the
captions burned in, so the frame is rendered fresh from the engine project with an empty caption list.
Run after the episode is built: python -m pipeline.cover episodes/queue/<id>.json → out/<id>-cover.jpg
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .paths import ENGINE, OUT, ROOT

FPS = 30
FONT = ENGINE / "public" / "fonts" / "Poppins-Bold.ttf"
WIDTH, HEIGHT = 1080, 1920


COVERS = ROOT / "show" / "covers.json"
DEFAULT = {"y": 0.17}   # text at the top; with no "at", pick_moment chooses the narrator's first strong close-up
STRONG = {"hollowShock", "scream", "worried", "grittedAngry", "bigHappy", "laugh", "smug", "nervous", "angryFrown",
          "angryTalk", "disgust"}


def pick_moment(ep: dict, shots: list[dict], words: list[dict]) -> float:
    """seconds into the video of the narrator's first close-up with a strong face (in the first half),
    else their first close-up, else 1.5 s"""
    beats = ep.get("beats", [])
    close = [k for k, b in enumerate(beats, 1) if b.get("shot") == "close" and (b.get("who") or [None])[0] == "me"]
    strong = [k for k in close if beats[k - 1].get("face") in STRONG and k <= max(3, len(beats) // 2)]
    for k in (strong or close)[:1]:
        first = next((s for s in shots if s["id"].endswith(f"_b{k}")), None)
        if first and first["cue"] < len(words):
            return round(words[first["cue"]]["t"] + 0.6, 2)
    return 1.5


def cover_table() -> dict:
    return json.loads(COVERS.read_text(encoding="utf-8")) if COVERS.exists() else {}


def cover_spec(ep: dict, table: dict | None = None) -> dict | None:
    """the episode's own posts.cover, else its entry in show/covers.json, else None"""
    own = ep.get("posts", {}).get("cover")
    if own:
        return own
    entry = (cover_table() if table is None else table).get(ep["id"])
    if not entry:
        return None
    entry = {"text": entry} if isinstance(entry, str) else entry
    return {**DEFAULT, **entry}


def lines(text: str, per_line: int = 13) -> list[str]:
    """one line, or two split near the middle when it's long"""
    text = " ".join(text.upper().split())
    if len(text) <= per_line or " " not in text:
        return [text] if text else []
    words = text.split(" ")
    best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return [" ".join(words[:best]), " ".join(words[best:])]


def text_filter(rows: list[str], top: float, folder: Path) -> str:
    """drawtext filters: white Poppins Bold, thick black outline, centred, sized so the longest line fits"""
    if not rows:
        return "null"
    size = int(min(150, 0.9 * WIDTH / (0.72 * max(len(r) for r in rows))))
    parts = []
    for i, row in enumerate(rows):
        f = folder / f"line{i}.txt"
        f.write_text(row, encoding="utf-8")  # textfile= avoids escaping quotes and colons
        y = int(top * HEIGHT + i * size * 1.12)
        parts.append(f"drawtext=fontfile={FONT}:textfile={f}:fontsize={size}:fontcolor=white:borderw={max(6, size // 10)}"
                     f":bordercolor=black:shadowcolor=black@0.45:shadowx=0:shadowy={size // 14}:x=(w-text_w)/2:y={y}")
    return ",".join(parts)


def remotion_flags() -> list[str]:
    from .make_episode import remotion_flags as flags  # same browser / GL settings as the video render
    return flags(concurrency=1)


def make_cover(ep: dict, cover: dict | None = None, dest: Path | None = None) -> Path | None:
    """the episode's own cover, or any other moment of it (cover={"at": s, "text": ...}) saved to dest"""
    cover = cover or cover_spec(ep)
    if not cover:
        return None
    project = ENGINE / "projects" / ep["id"]
    if "at" not in cover:
        story = json.loads((project / "story.json").read_text(encoding="utf-8"))
        words = json.loads((project / "words.json").read_text(encoding="utf-8"))["words"]
        cover = {**cover, "at": pick_moment(ep, story["shots"], words)}
    final = json.loads((project / "final.json").read_text(encoding="utf-8"))
    final["captions"] = []
    final.pop("audio", None)
    props = project / "cover.json"
    props.write_text(json.dumps(final), encoding="utf-8")
    dest = dest or OUT / f"{ep['id']}-cover.jpg"
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.png"
        frame = round(float(cover["at"]) * FPS)
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "Final", str(raw), f"--frame={frame}",
                        f"--props=projects/{ep['id']}/cover.json", "--scale=1.5", *remotion_flags()],
                       cwd=ENGINE, check=True)
        vf = f"scale={WIDTH}:{HEIGHT}:flags=lanczos," + text_filter(lines(cover.get("text", "")),
                                                                  float(cover.get("y", 0.18)), Path(tmp))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-vf", vf, "-q:v", "2", str(dest)], check=True)
    props.unlink(missing_ok=True)
    print(f"✓ {dest}", flush=True)
    return dest


def main(argv: list[str]) -> int:
    for p in argv:
        make_cover(json.loads(Path(p).read_text(encoding="utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
