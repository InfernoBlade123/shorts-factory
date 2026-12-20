"""Cover image for an episode: one frame drawn again without captions (1080x1920), with optional big text on top.

The episode's posts.cover picks the moment ({"at": seconds, "text": "...", "y": 0.18}). The finished mp4 has the
captions burned in, so the frame is rendered fresh from the engine project with an empty caption list.
Run after the episode is built: python -m pipeline.cover episodes/queue/<id>.json → out/<id>-cover.jpg
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .paths import ENGINE, OUT

FPS = 30
FONT = ENGINE / "public" / "fonts" / "Poppins-Bold.ttf"
WIDTH, HEIGHT = 1080, 1920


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
    cover = cover or ep.get("posts", {}).get("cover")
    if not cover:
        return None
    project = ENGINE / "projects" / ep["id"]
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
