import copy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def characters():
    return json.loads((ROOT / "show" / "characters.json").read_text())


@pytest.fixture
def episode():
    return copy.deepcopy({
        "id": "ep001-test",
        "title": "Test episode",
        "set": "classroom",
        "music": "chill",
        "cast": ["maya", "dev"],
        "hook_text": "He did WHAT?",
        "lines": [
            {"speaker": "maya", "text": "You spent all of it?", "emotion": "shocked", "shot": "closeup_speaker"},
            {"speaker": "dev", "text": "On a hat. A really good hat.", "emotion": "smug", "action": "shrug"},
        ],
        "end_card": "Part 2?",
        "hashtags": ["#story", "#animation"],
        "posts": {"youtube_title": "He spent it ALL on a hat", "description": "Would you forgive him?"},
    })
