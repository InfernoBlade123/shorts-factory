"""Loading and checking episode files."""
import json
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator

from .director import check_episode, script_of
from .narrate import tokens
from .paths import ENGINE, SCHEMA, SHOW

MIN_WORDS, MAX_WORDS = 150, 470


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
    if not MIN_WORDS <= n <= MAX_WORDS:
        errors.append(f"the story has {n} words; keep it between {MIN_WORDS} and {MAX_WORDS} (about 370-435 for 2 minutes)")
    return errors


def check_cast(cast: dict, workdir: Path) -> list[str]:
    """the engine's own check of the characters (colours, hair styles, outfit kinds)"""
    workdir.mkdir(parents=True, exist_ok=True)
    f = workdir / "cast.json"
    f.write_text(json.dumps(cast, indent=1), encoding="utf-8")
    r = subprocess.run(["npx", "tsx", "scripts/validate.ts", str(f)], cwd=ENGINE, capture_output=True, text=True)
    return [] if r.returncode == 0 else [f"cast: {(r.stdout + r.stderr).strip()}"]
