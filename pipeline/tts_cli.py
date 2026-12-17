"""Kokoro from the command line: read a text file aloud into a WAV, one paragraph per line, with a pause between.

Used by other formats' tools that take "any TTS command" (the cinematic-film skill's tts_say.py --cmd):

  python -m pipeline.tts_cli {txt} {out} --voice am_puck --speed 1.0 --pause 650
"""
import argparse
import sys

import numpy as np
import soundfile as sf

from .voice import SR, synthesize_line


def read_aloud(paragraphs: list[str], voice: str, speed: float = 1.0, pause_ms: int = 650) -> np.ndarray:
    gap = np.zeros(int(SR * pause_ms / 1000), dtype=np.float32)
    parts: list[np.ndarray] = []
    for i, line in enumerate(paragraphs):
        audio, _ = synthesize_line(line, voice, speed)
        parts += ([gap] if i else []) + [audio]
    return np.concatenate(parts) if parts else gap


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("txt")
    ap.add_argument("out")
    ap.add_argument("--voice", default="am_puck")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--pause", type=int, default=650, help="silence between paragraphs, ms")
    a = ap.parse_args(argv)
    with open(a.txt, encoding="utf-8") as f:
        paragraphs = [p.strip() for p in f.read().split("\n\n") if p.strip()]
    sf.write(a.out, read_aloud(paragraphs, a.voice, a.speed, a.pause), SR)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
