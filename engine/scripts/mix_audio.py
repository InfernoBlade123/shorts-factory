"""Voice + music bed + sound effects, mixed to one file that stops dead at the end of speech.

usage: python mix_audio.py <narration.wav> <words.json> <out.wav> [--music music.wav] [--sounds sounds.json] [--bed-db 7] [--sfx-dir sfx]

- words.json comes from align.py (it holds the end of speech); sounds.json comes from build-video.ts.
- Without --music, a plain pad (slow chords of sine partials) is synthesised as a stand-in.
- Sounds are synthesised here: "hit" = a short low thump (the reference has one on about a third of its cuts),
  "whoosh" = a filtered-noise sweep. Any other type is a recording: <sfx dir>/<type>.wav (see sfx_fetch.py).
  A sound with "dur" is a background layer (rain, fire): the file is looped for that long, in step with the
  video's clock so it runs on unbroken across cuts. "gain" is in dB (0 = default level for its kind).
Measured on the reference: bed about 6-8 dB under the voice, no detectable tempo, effectively mono, hard stop.
- The voice gets a light polish (--voice-fx clean): rumble cut, a little warmth and presence, gentle compression.
- The bed ducks: it sits --bed-db under the voice while someone talks and rises by --duck-db in real pauses
  (gaps under about 0.4 s are held, so it never pumps between sentences). A music file also gets a small dip
  at 2.4 kHz, where the voice's consonants live."""
import argparse, json, subprocess, wave
import numpy as np, imageio_ffmpeg

SR = 48000
ap = argparse.ArgumentParser()
ap.add_argument("narration"); ap.add_argument("words"); ap.add_argument("out")
ap.add_argument("--music"); ap.add_argument("--sounds"); ap.add_argument("--bed-db", type=float, default=7.0); ap.add_argument("--sfx-dir", default="sfx")
ap.add_argument("--duck-db", type=float, default=4.0); ap.add_argument("--voice-fx", choices=["clean", "off"], default="clean")
a = ap.parse_args()

VOICE_FX = ("highpass=f=70,equalizer=f=200:t=q:w=1.2:g=1.5,equalizer=f=3200:t=q:w=1.4:g=2,"
            "acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5")
MUSIC_FX = "equalizer=f=2400:t=q:w=1:g=-4"

def load(path, af=None):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path, *(["-af", af] if af else []),
                          "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

end = json.load(open(a.words, encoding="utf-8"))["speech_end"]
n = int(end * SR)
voice = load(a.narration, VOICE_FX if a.voice_fx == "clean" else None)[:n]; voice = np.pad(voice, (0, n - len(voice)))
if a.music:
    bed = load(a.music, MUSIC_FX)
    while len(bed) < n:                       # a short track repeats with a 2 s equal-power crossfade, not a hard jump
        k = min(2 * SR, len(bed) // 4); q = np.linspace(0, np.pi / 2, k, dtype=np.float32)
        bed = np.concatenate([bed[:-k], bed[-k:] * np.cos(q) + bed[:k] * np.sin(q), bed[k:]])
    bed = bed[:n]
else:
    t = np.arange(n) / SR; bed = np.zeros(n, np.float32)
    chords = [(146.83, 220.0, 293.66, 349.23), (130.81, 196.0, 261.63, 329.63), (116.54, 174.61, 233.08, 293.66), (130.81, 196.0, 246.94, 329.63)]
    for ci, ch in enumerate(chords):
        env = np.clip(1 - np.abs(((t / 5.0 - ci + 0.5) % len(chords)) - 0.5), 0, 1) ** 1.5  # slow cross-fades, no beat
        for f in ch:
            bed += env * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t + 0.3) + 0.15 * np.sin(2 * np.pi * 3 * f * t))
    bed *= 1 + 0.05 * np.sin(2 * np.pi * 0.2 * t)
rms = lambda x: float(np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean() + 1e-12))
voice *= 0.25 / rms(voice)                      # voice to about -12 dBFS RMS while speaking
bed *= (0.25 / rms(bed)) * 10 ** (-a.bed_db / 20)
bed[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))   # no click at the start; the END is a hard stop on purpose

def duck_gain(voice, lift_db, hold=0.4, attack=0.08, release=0.5, frame=0.01):
    """1.0 while someone talks, up to 10^(lift/20) in pauses longer than `hold`; smoothed so it swells, never jumps"""
    f = int(frame * SR); m = len(voice) // f + 1
    env = np.sqrt(np.add.reduceat(np.pad(voice, (0, m * f - len(voice))) ** 2, np.arange(0, m * f, f)) / f)
    talking = env > 0.1 * env.max()
    h = int(hold / frame)                                            # fill short gaps: sentences stay "talking"
    idx = np.flatnonzero(talking)
    for a0, a1 in zip(idx[:-1], idx[1:]):
        if 1 < a1 - a0 <= h: talking[a0:a1] = True
    target = np.where(talking, 1.0, 10 ** (lift_db / 20))
    g = np.empty(m); g[0] = 1.0
    ka, kr = frame / attack, frame / release
    for i in range(1, m):                                            # fast down when the voice starts, slow up after
        k = ka if target[i] < g[i - 1] else kr
        g[i] = g[i - 1] + k * (target[i] - g[i - 1])
    return np.interp(np.arange(len(voice)), np.arange(m) * f, g).astype(np.float32)

if a.duck_db > 0 and a.bed_db < 100:
    bed *= duck_gain(voice, a.duck_db)

def hit():
    d = int(0.45 * SR); t = np.arange(d) / SR
    f = 46 + 60 * np.exp(-t / 0.05)                                  # pitch drops from about 105 Hz to 46 Hz
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)
    click = np.random.default_rng(1).standard_normal(d) * np.exp(-t / 0.006) * 0.25
    click = np.convolve(click, np.ones(24) / 24, mode="same")        # dull the click
    return (body + click) * 0.28

def whoosh():
    d = int(0.8 * SR); t = np.arange(d) / SR
    noise = np.random.default_rng(2).standard_normal(d)
    dark = np.convolve(noise, np.ones(90) / 90, mode="same") * 6; bright = np.convolve(noise, np.ones(10) / 10, mode="same") * 2
    sweep = np.sin(np.pi * t / 0.8) ** 2                             # opens up, then closes
    return (dark * (1 - sweep) + bright * sweep) * np.sin(np.pi * t / 0.8) ** 1.5 * 0.30

fx = np.zeros(n, np.float32); count = 0
if a.sounds:
    import os
    make = {"hit": hit, "whoosh": whoosh}; files = {}
    def clip(kind):
        if kind not in files:
            path = os.path.join(a.sfx_dir, kind + ".wav")
            if not os.path.exists(path): raise SystemExit(f"sound '{kind}': no such built-in sound and no file {path}")
            files[kind] = load(path)
        return files[kind]
    ONE_SHOT_PEAK, LAYER_RMS = 0.30, 0.25 * 10 ** (-16 / 20)        # one-shots peak a little under the voice; layers sit 16 dB under it
    for s in json.load(open(a.sounds, encoding="utf-8")):
        i0 = int(s["t"] * SR); g = 10 ** (s.get("gain", 0) / 20)
        if i0 >= n: continue                                         # nothing sounds after the dead stop
        if s["type"] in make and not os.path.exists(os.path.join(a.sfx_dir, s["type"] + ".wav")): w = make[s["type"]]() * g  # a real hit.wav / whoosh.wav wins
        elif s.get("dur"):                                           # background layer, looped in step with the clock
            c = clip(s["type"]); d = int(s["dur"] * SR); idx = (i0 + np.arange(d)) % len(c)
            w = c[idx] * (LAYER_RMS / rms(c)) * g
            f = min(d // 2, int(0.04 * SR)); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f)
        else:
            c = clip(s["type"]); w = c * (ONE_SHOT_PEAK / max(1e-6, np.abs(c).max())) * g
        w = w[: n - i0]; fx[i0:i0 + len(w)] += w; count += 1
fx = np.tanh(fx / 0.45) * 0.45                       # loud effects are squashed instead of pulling the whole mix down
mix = voice + bed + fx
over = np.abs(mix) > 0.7                              # untouched below 0.7; only the rare peaks above it are rounded off, so the voice keeps its level
mix[over] = np.sign(mix[over]) * (0.7 + 0.27 * np.tanh((np.abs(mix[over]) - 0.7) / 0.27))
with wave.open(a.out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(f"wrote {a.out}: {n / SR:.2f} s, bed {a.bed_db} dB under the voice (+{a.duck_db} dB in pauses), voice fx {a.voice_fx}, {count} sounds, {'music file' if a.music else 'synthesised pad'}")
