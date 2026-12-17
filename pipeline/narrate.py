"""Narration: the whole story script read by one Kokoro voice, plus a time for every word.

Kokoro's ONNX models give no word timings, so the script is read one sentence at a time. That gives the exact
start and end of every sentence. Inside a sentence, the pauses Kokoro leaves at commas are found in the audio and
matched to the commas; the words between pauses share the time by their length. On GitHub Actions the times are
then refined by faster-whisper (pipeline/align.py) when it is installed; this estimate is the fallback.

Words are counted exactly as the engine counts them: the script split on spaces, keeping every piece that has a
letter or a digit. Word indices in episode files refer to this list.
"""
import re

import numpy as np

from .voice import SR, synthesize_line

SENTENCE_GAP = 0.30  # seconds of silence between sentences (the reference style: median 0.36 s incl. breaths)
_FRAME = int(0.01 * SR)  # 10 ms analysis frames


def norm(word: str) -> str:
    return re.sub(r"[^a-z0-9']", "", word.lower().replace("\u2019", "'"))


def tokens(text: str) -> list[str]:
    """the script's words, as the engine and captions count them"""
    return [w for w in text.replace("/", " ").split() if norm(w)]


def sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text.replace("/", " ")).strip()
    parts = re.split(r"(?<=[.!?\u2026])[\"\u201d']?\s+", text)
    return [p.strip() for p in parts if tokens(p)]


def _levels(audio: np.ndarray) -> np.ndarray:
    n = len(audio) // _FRAME
    rms = np.sqrt((audio[: n * _FRAME].reshape(n, _FRAME) ** 2).mean(axis=1) + 1e-12)
    return 20 * np.log10(rms / (np.abs(audio).max() + 1e-9))


def trim(audio: np.ndarray, floor_db: float = -42.0, pad: float = 0.03) -> np.ndarray:
    db = _levels(audio)
    loud = np.nonzero(db > floor_db)[0]
    if not len(loud):
        return audio
    a = max(0, loud[0] * _FRAME - int(pad * SR))
    b = min(len(audio), (loud[-1] + 1) * _FRAME + int(pad * SR))
    return audio[a:b]


def _gaps(audio: np.ndarray, floor_db: float = -38.0, min_len: float = 0.09) -> list[tuple[float, float]]:
    """silent stretches inside speech, as (start, end) seconds, longest first"""
    quiet = _levels(audio) < floor_db
    out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if i > 0 and j < len(quiet) and (j - i) * 0.01 >= min_len:
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return sorted(out, key=lambda g: g[0] - g[1])


def _weight(word: str) -> float:
    core = norm(word)
    digits = sum(c.isdigit() for c in core)
    return len(core) + 2.0 * digits + 2.0


def _spread(words: list[str], t0: float, t1: float) -> list[tuple[float, float]]:
    w = np.array([_weight(x) for x in words])
    edges = t0 + (t1 - t0) * np.concatenate([[0], np.cumsum(w)]) / w.sum()
    return [(float(edges[i]), float(edges[i + 1])) for i in range(len(words))]


def word_times(sentence: str, audio: np.ndarray) -> list[tuple[float, float]]:
    """start and end (seconds, from the start of this trimmed sentence audio) for each word"""
    words = tokens(sentence)
    dur = len(audio) / SR
    breaks = [i for i, w in enumerate(words[:-1]) if re.search(r"[,;:\u2014\u2013-]$|[,;:][\"\u201d']?$", w)]
    gaps = _gaps(audio)
    if breaks and len(gaps) >= len(breaks):
        chosen = sorted(gaps[: len(breaks)])
        out, start, w0 = [], 0.0, 0
        for b, (g0, g1) in zip(breaks, chosen):
            out += _spread(words[w0:b + 1], start, g0)
            start, w0 = g1, b + 1
        return out + _spread(words[w0:], start, dur)
    return _spread(words, 0.0, dur)


def pause_after(sentence: str, gap: float = SENTENCE_GAP) -> float:
    """the silence after a sentence: a beat longer after a punch (a fragment of 3 words or fewer, like "Pop."
    or "Mud. Miles of it."), a shout or a question, so the line lands and its sound effect has room"""
    if sentence.rstrip("\"\u201d'").endswith("\u2026") or sentence.rstrip().endswith("..."):
        return gap * 2.0
    if len(tokens(sentence)) <= 3 or sentence.rstrip("\"\u201d'").endswith(("!", "?")):
        return gap * 1.5
    return gap


def narrate(script: str, voice: str, speed: float = 1.0, gap: float = SENTENCE_GAP,
            lead_in: float = 0.08) -> tuple[np.ndarray, dict]:
    """returns (audio at 24 kHz, {"speech_end", "words": [{"w", "t", "end"}]})"""
    pieces = [np.zeros(int(lead_in * SR), np.float32)]
    words, t, pause = [], lead_in, gap
    for s in sentences(script):
        audio, _ = synthesize_line(s, voice, speed)
        audio = trim(audio)
        for w, (a, b) in zip(tokens(s), word_times(s, audio)):
            words.append({"w": w, "t": round(t + a, 3), "end": round(t + b, 3)})
        pause = pause_after(s, gap)
        pieces += [audio, np.zeros(int(pause * SR), np.float32)]
        t += len(audio) / SR + pause
    speech_end = round(t - pause, 3)
    expected = tokens(script)
    assert [x["w"] for x in words] == expected, "word list does not match the script"
    return np.concatenate(pieces), {"speech_end": speech_end, "words": words}
