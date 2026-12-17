"""Mixes voice clips and background music into one track."""
import numpy as np

MUSIC_GAIN = 0.25
DUCKED_GAIN = 0.08
RAMP_S = 0.15


def mix_audio(clips, starts_s, total_s, music, sr) -> np.ndarray:
    n = int(round(total_s * sr))
    voice = np.zeros(n, dtype=np.float32)
    speaking = np.zeros(n, dtype=bool)
    for clip, start in zip(clips, starts_s):
        a = int(round(start * sr))
        b = min(n, a + len(clip))
        voice[a:b] += clip[: b - a]
        speaking[a:b] = True
    out = voice
    if music is not None and len(music):
        reps = int(np.ceil(n / len(music)))
        bed = np.tile(music, reps)[:n].astype(np.float32)
        gain = np.where(speaking, DUCKED_GAIN, MUSIC_GAIN).astype(np.float32)
        k = max(1, int(RAMP_S * sr))
        kernel = np.ones(k, dtype=np.float32) / k
        # smooth gain changes so music fades instead of jumping
        gain = np.convolve(np.pad(gain, (k // 2, k - 1 - k // 2), mode="edge"), kernel, mode="valid")
        out = voice + bed * gain
    return out.astype(np.float32)
