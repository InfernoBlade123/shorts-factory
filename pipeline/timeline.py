"""Turns an episode + its voice clips into the timeline the renderer draws from."""
import math
import re

import numpy as np

FPS = 30
WIDTH, HEIGHT = 1080, 1920
LEAD_IN = 0.3
GAP = 0.25
TAIL = 1.5


def layout_lines(clips: list[np.ndarray], sr: int) -> tuple[list[float], float]:
    """Start time (s) of each clip and the total episode length (s)."""
    starts, t = [], LEAD_IN
    for clip in clips:
        starts.append(round(t, 4))
        t += len(clip) / sr + GAP
    total = (t - GAP if clips else t) + TAIL
    return starts, round(total, 4)


def _word_frames(text: str, start: int, end: int) -> list[dict]:
    words = text.split()
    weights = [max(1, len(re.sub(r"\W", "", w))) for w in words]
    total, cum, out = sum(weights), 0, []
    prev = start
    for word, weight in zip(words, weights):
        cum += weight
        nxt = start + round((end - start) * cum / total)
        out.append({"text": word, "startFrame": prev, "endFrame": nxt})
        prev = nxt
    return out


def _mouth_values(clip: np.ndarray, sr: int, n_frames: int) -> list[float]:
    per = sr / FPS
    rms = []
    for f in range(n_frames):
        seg = clip[int(f * per): int((f + 1) * per)]
        rms.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    peak = max(rms) if rms else 0.0
    if peak <= 1e-6:
        return [0.0] * n_frames
    return [round(min(1.0, (v / peak) ** 0.7), 2) if v / peak > 0.08 else 0.0 for v in rms]


def build_timeline(ep: dict, characters: dict, clips: list[np.ndarray], sr: int) -> dict:
    starts, total = layout_lines(clips, sr)
    n_frames = math.ceil(round(total * FPS, 6))
    mouth = {cid: [0.0] * n_frames for cid in ep["cast"]}
    lines = []
    for line, clip, start in zip(ep["lines"], clips, starts):
        s = round(start * FPS)
        e = round((start + len(clip) / sr) * FPS)
        for i, v in enumerate(_mouth_values(clip, sr, e - s)):
            if s + i < n_frames:
                mouth[line["speaker"]][s + i] = v
        lines.append({
            "speaker": line["speaker"],
            "text": line["text"],
            "emotion": line.get("emotion", "neutral"),
            "action": line.get("action", "none"),
            "shot": line.get("shot", "two_shot"),
            "startFrame": s,
            "endFrame": e,
            "words": _word_frames(line["text"], s, e),
        })
    cast = [{"id": cid, "name": characters[cid]["name"], "colors": characters[cid]["colors"],
             "hair": characters[cid].get("hair", "short")} for cid in ep["cast"]]
    return {
        "fps": FPS, "width": WIDTH, "height": HEIGHT, "durationInFrames": n_frames,
        "set": ep["set"], "cast": cast, "lines": lines, "mouth": mouth,
        "hookText": ep["hook_text"], "endCard": ep["end_card"],
        "audio": {"starts": starts, "totalSeconds": total},
    }
