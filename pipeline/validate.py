"""python -m pipeline.validate episodes/queue/*.json  — exit 1 if any file has problems."""
import sys
from pathlib import Path

from .episode import load_characters, load_episode, validate_episode


def main(argv: list[str]) -> int:
    characters = load_characters()
    files = [Path(a) for a in argv] or sorted(Path("episodes/queue").glob("*.json"))
    bad = 0
    for f in files:
        try:
            ep = load_episode(f)
        except Exception as exc:  # malformed JSON
            print(f"✗ {f}: cannot read: {exc}")
            bad += 1
            continue
        errors = validate_episode(ep, characters)
        if ep.get("id") and f.stem != ep["id"]:
            errors.append(f"file name must be {ep['id']}.json")
        if errors:
            bad += 1
            print(f"✗ {f}")
            for e in errors:
                print(f"    - {e}")
        else:
            print(f"✓ {f}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
