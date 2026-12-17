"""Sounds made in code (no recording, nothing to license): hiss.wav and heartbeat.wav.

usage: python synth_sfx.py <sfx dir>"""
import sys
import wave

import numpy as np

SR = 48000


def write(path, x):
    x = x / max(1e-6, np.abs(x).max()) * 0.8
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def smooth(x, n):
    return np.convolve(x, np.ones(n) / n, mode="same")


def hiss(seconds=1.8):
    """steam: bright noise, a quick swell and a long tail, with a slight flutter"""
    t = np.arange(int(seconds * SR)) / SR
    noise = np.random.default_rng(7).standard_normal(len(t))
    bright = noise - smooth(noise, 6)                    # keep the top end (above about 8 kHz at 48 kHz)
    body = smooth(noise, 3) - smooth(noise, 24)          # the "sss" band, roughly 2-16 kHz
    env = np.minimum(t / 0.06, 1) * np.exp(-np.maximum(t - 0.25, 0) / 0.55)
    flutter = 1 + 0.12 * np.sin(2 * np.pi * 23 * t)
    return (0.6 * body + 0.4 * bright) * env * flutter


def heartbeat(beats=2, gap=0.75):
    """two low thumps a beat ("lub-dub"), `beats` times"""
    out = np.zeros(int((beats * gap + 0.6) * SR))
    for b in range(beats):
        for offset, level in ((0.0, 1.0), (0.24, 0.7)):
            d = int(0.32 * SR); t = np.arange(d) / SR
            f = 42 + 38 * np.exp(-t / 0.03)                  # pitch falls fast: a chest thump, not a tone
            thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07) * np.minimum(t / 0.004, 1)
            i0 = int((b * gap + offset) * SR)
            out[i0:i0 + d] += thump * level
    return out


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "sfx"
    write(f"{folder}/hiss.wav", hiss())
    write(f"{folder}/heartbeat.wav", heartbeat())
    print(f"wrote {folder}/hiss.wav, {folder}/heartbeat.wav")
