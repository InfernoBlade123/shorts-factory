"""Background music: your own royalty-free tracks if present, else a generated one."""
import hashlib
import subprocess

import numpy as np

from .paths import MUSIC_DIR

# chord roots (Hz) and chord type per mood; 4 chords x 2 s, looped
_MOODS = {
    "chill": ([220.0, 174.61, 261.63, 196.0], "maj7"),
    "funny": ([261.63, 293.66, 329.63, 392.0], "maj"),
    "tense": ([110.0, 116.54, 110.0, 103.83], "min"),
    "sad": ([220.0, 174.61, 130.81, 196.0], "min"),
}
_INTERVALS = {"maj": [0, 4, 7], "min": [0, 3, 7], "maj7": [0, 4, 7, 11]}


def default_music(seconds: float, sr: int, mood: str) -> np.ndarray:
    roots, kind = _MOODS.get(mood, _MOODS["chill"])
    chord_len = int(2.0 * sr)
    t = np.arange(chord_len) / sr
    env = np.minimum(1, t / 0.4) * np.minimum(1, (2.0 - t) / 0.4)
    pluck_env = np.exp(-t * 6)
    loop = []
    for root in roots:
        freqs = [root * 2 ** (i / 12) for i in _INTERVALS[kind]]
        pad = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) for f in freqs)
        pluck = np.sin(2 * np.pi * freqs[-1] * 2 * t) * pluck_env
        loop.append(env * pad / (len(freqs) * 1.3) * 0.5 + 0.15 * pluck)
    loop = np.concatenate(loop).astype(np.float32)
    n = int(round(seconds * sr))
    out = np.tile(loop, int(np.ceil(n / len(loop))))[:n]
    return (out / max(1e-6, float(np.abs(out).max())) * 0.6).astype(np.float32)


def _decode(path, sr: int) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    peak = float(np.abs(audio).max()) if len(audio) else 0
    return audio / peak * 0.6 if peak > 0 else audio


def pick_music(mood: str, episode_id: str, seconds: float, sr: int):
    """Tracks in assets/music/<mood>/ (or assets/music/) win; else generated."""
    if mood == "none":
        return None
    tracks = sorted((MUSIC_DIR / mood).glob("*.*")) if (MUSIC_DIR / mood).is_dir() else []
    tracks = [t for t in tracks if t.suffix.lower() in {".mp3", ".wav", ".m4a", ".ogg"}]
    if tracks:
        idx = int(hashlib.sha1(episode_id.encode()).hexdigest(), 16) % len(tracks)
        return _decode(tracks[idx], sr)
    return default_music(seconds, sr, mood)
