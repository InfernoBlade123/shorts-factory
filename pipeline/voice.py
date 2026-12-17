"""Text-to-speech with Kokoro (free, runs locally, no account needed)."""
import re
from functools import lru_cache

import numpy as np

from .paths import MODELS

SR = 24000
_EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F900-\U0001F9FF\uFE0F\u200D]+"
)


def clean_for_tts(text: str) -> str:
    text = _EMOJI.sub(" ", text).replace("#", "")
    return re.sub(r"\s+", " ", text).strip()


@lru_cache(maxsize=1)
def _engine():
    from kokoro_onnx import Kokoro

    return Kokoro(str(MODELS / "kokoro-v1.0.int8.onnx"), str(MODELS / "voices-v1.0.bin"))


def synthesize_line(text: str, voice: str, speed: float = 1.0) -> tuple[np.ndarray, int]:
    spoken = clean_for_tts(text)
    if not re.search(r"[A-Za-z0-9]", spoken):
        return np.zeros(int(0.4 * SR), dtype=np.float32), SR
    audio, sr = _engine().create(spoken, voice=voice, speed=speed, lang="en-us")
    assert sr == SR, f"unexpected sample rate {sr}"
    return np.asarray(audio, dtype=np.float32), sr
