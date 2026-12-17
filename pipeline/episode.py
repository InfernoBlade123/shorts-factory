"""Loading and checking episode files."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from .paths import CHARACTERS, SCHEMA

DEFAULTS = {"emotion": "neutral", "action": "none", "shot": "two_shot"}


def load_characters(path: Path = CHARACTERS) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_episode(path: Path) -> dict:
    ep = json.loads(Path(path).read_text(encoding="utf-8"))
    ep.setdefault("music", "chill")
    for line in ep.get("lines", []):
        for key, value in DEFAULTS.items():
            line.setdefault(key, value)
    return ep


def validate_episode(ep: dict, characters: dict) -> list[str]:
    """Return a list of human-readable problems; an empty list means the episode is OK."""
    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    errors = [
        f"{'/'.join(str(p) for p in err.path) or '(top)'}: {err.message}"
        for err in sorted(validator.iter_errors(ep), key=lambda e: list(e.path))
    ]
    cast = ep.get("cast", []) if isinstance(ep.get("cast"), list) else []
    for member in cast:
        if member not in characters:
            errors.append(f"cast: '{member}' is not in show/characters.json")
    for i, line in enumerate(ep.get("lines", []) or []):
        speaker = line.get("speaker") if isinstance(line, dict) else None
        if speaker is None:
            continue
        if speaker not in characters:
            errors.append(f"lines/{i}: speaker '{speaker}' is not in show/characters.json")
        elif speaker not in cast:
            errors.append(f"lines/{i}: speaker '{speaker}' is not in this episode's cast")
    return errors
