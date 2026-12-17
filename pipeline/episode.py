"""Loading and checking episode files."""
import json
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator

from .director import check_episode, script_of
from .narrate import tokens
from .paths import ENGINE, SCHEMA, SHOW

MIN_WORDS, MAX_WORDS = 150, 470  # the 2-minute limits, used when show.json has no length presets


def length_preset(ep: dict, show: dict | None = None) -> tuple[str, dict]:
    """(name, preset) for this episode: its own "length", else the show's default (show.json "lengths")"""
    show = load_show() if show is None else show
    presets = {k: v for k, v in show.get("lengths", {}).items() if not k.startswith("_")}
    name = ep.get("length") or show.get("length", "2min")
    if name not in presets:
        return name, {"words": [370, 435], "limit": [MIN_WORDS, MAX_WORDS]}
    return name, presets[name]


def load_show(path: Path = SHOW) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_episode(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_episode(ep: dict) -> list[str]:
    """Return a list of human-readable problems; an empty list means the episode is OK."""
    validator = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
    errors = [
        f"{'/'.join(str(p) for p in err.path) or '(top)'}: {err.message}"
        for err in sorted(validator.iter_errors(ep), key=lambda e: list(e.path))
    ]
    if errors:
        return errors
    errors += check_episode(ep)
    n = len(tokens(script_of(ep)))
    name, preset = length_preset(ep)
    lo, hi = preset["limit"]
    if not lo <= n <= hi:
        a, b = preset["words"]
        errors.append(f"the story has {n} words; a '{name}' episode needs {lo} to {hi} (aim for {a}-{b})")
    return errors


def check_cast(cast: dict, workdir: Path) -> list[str]:
    """the engine's own check of the characters (colours, hair styles, outfit kinds)"""
    workdir.mkdir(parents=True, exist_ok=True)
    f = workdir / "cast.json"
    f.write_text(json.dumps(cast, indent=1), encoding="utf-8")
    r = subprocess.run(["npx", "tsx", "scripts/validate.ts", str(f)], cwd=ENGINE, capture_output=True, text=True)
    return [] if r.returncode == 0 else [f"cast: {(r.stdout + r.stderr).strip()}"]
