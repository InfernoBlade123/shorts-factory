"""python -m pipeline.validate episodes/queue/*.json  — exit 1 if any file has problems.

Also prints each story's length in words and its estimated running time."""
import sys
from pathlib import Path

from .director import script_of
from .episode import check_cast, length_preset, load_episode, validate_episode
from .narrate import sentences, tokens
from .paths import ENGINE, OUT

WPM = 188  # the narration pace the style is built on


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv] or sorted(Path("episodes/queue").glob("*.json"))
    engine_ready = (ENGINE / "node_modules").exists()
    bad = 0
    for f in files:
        try:
            ep = load_episode(f)
        except Exception as exc:  # malformed JSON
            print(f"✗ {f}: cannot read: {exc}")
            bad += 1
            continue
        errors = validate_episode(ep)
        if ep.get("id") and f.stem != ep["id"]:
            errors.append(f"file name must be {ep['id']}.json")
        if not errors and engine_ready:
            errors += check_cast(ep["cast"], OUT / ep["id"])
        if errors:
            bad += 1
            print(f"✗ {f}")
            for e in errors:
                print(f"    - {e}")
        else:
            script = script_of(ep)
            n = len(tokens(script))
            print(f"✓ {f}  ({n} words, {len(sentences(script))} sentences, {len(ep['beats'])} beats, "
                  f"about {n / WPM * 60:.0f} s, length '{length_preset(ep)[0]}')")
    if not engine_ready:
        print("(characters not checked: run `npm ci` in engine/ first)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
