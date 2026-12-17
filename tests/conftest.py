import copy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "tests" / "fixtures" / "ep900-demo-spark.json"


@pytest.fixture
def episode():
    return copy.deepcopy(json.loads(DEMO.read_text(encoding="utf-8")))


def fake_words(text: str, wps: float = 3.1) -> list[dict]:
    """evenly spaced word times, with a longer pause after each sentence (no voice model needed)"""
    from pipeline.narrate import tokens
    out, t = [], 0.1
    for w in tokens(text):
        out.append({"w": w, "t": round(t, 3), "end": round(t + 0.8 / wps, 3)})
        t += 1 / wps + (0.3 if w[-1] in ".!?" else 0)
    return out
