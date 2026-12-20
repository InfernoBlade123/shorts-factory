"""Render every queued episode that has no finished video yet, and upload it to the
"renders" release (video + posting text). Used by .github/workflows/produce.yml.

python -m pipeline.produce            # all new episodes
python -m pipeline.produce ep003-x    # force (re)render of one episode
python -m pipeline.produce --plan     # print todo=<JSON list> for the workflow's job matrix
"""
import json
import sys

from .make_episode import make
from .paths import OUT, QUEUE
from .publish import media_host


def main(argv: list[str]) -> int:
    plan = bool(argv) and argv[0] == "--plan"
    if plan:
        argv = argv[1:]
    queued = sorted(p.stem for p in QUEUE.glob("*.json"))
    if argv and argv[0]:
        todo = [e for e in argv if e in queued]
        missing = [e for e in argv if e not in queued]
        if missing:
            print(f"not in episodes/queue: {missing}")
            return 1
    else:
        done = set(media_host.list_rendered())
        todo = [e for e in queued if e not in done]
    if plan:  # one render job per episode; make the release now so parallel uploads don't race
        if todo:
            media_host.ensure_release(media_host.RENDERS_TAG, media_host._repo(), media_host.RENDERS_NOTES)
        print(f"todo={json.dumps(todo)}")
        return 0
    if not todo:
        print("Nothing new to render.")
        return 0
    failed = []
    for ep_id in todo:
        print(f"=== {ep_id} ===", flush=True)
        try:
            video = make(QUEUE / f"{ep_id}.json")
            cover = OUT / f"{ep_id}-cover.jpg"
            media_host.upload_render([video, OUT / f"{ep_id}.txt", *([cover] if cover.exists() else [])])
        except (Exception, SystemExit) as exc:  # keep going; report at the end
            failed.append(f"{ep_id}: {exc}")
            print(f"✗ {ep_id}: {exc}", flush=True)
    if failed:
        print("FAILED:\n  " + "\n  ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
