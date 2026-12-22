"""Render every queued episode that has no finished video yet, or whose episode file changed since
its video was made, and upload it to the "renders" release (video + posting text).
Used by .github/workflows/produce.yml. Each uploaded video is labelled with a stamp of its episode file.

python -m pipeline.produce            # all new episodes
python -m pipeline.produce ep003-x    # force (re)render of one episode
python -m pipeline.produce --plan     # print todo=<JSON list> for the workflow's job matrix
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from .make_episode import make
from .paths import OUT, QUEUE
from .publish import media_host


def episode_stamp(path: Path) -> str:
    """a short fingerprint of an episode file; the video made from it carries it as its label"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def _when(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def needs_render(ep_id: str, stamp: str, assets: dict, last_commit: str) -> bool:
    """no video yet, or the video was made from another version of the episode"""
    a = assets.get(ep_id)
    if a is None:
        return True
    if a.get("label"):
        return a["label"] != stamp
    # videos from before stamps: redo it if the episode was committed after the upload
    return bool(last_commit) and _when(last_commit) > _when(a["updatedAt"])


def _last_commit(path: Path) -> str:
    res = subprocess.run(["git", "log", "-1", "--format=%cI", "--", str(path)], capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""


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
        assets = media_host.rendered_assets()
        todo = [e for e in queued
                if needs_render(e, episode_stamp(QUEUE / f"{e}.json"), assets, _last_commit(QUEUE / f"{e}.json"))]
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
            media_host.upload_render([video, OUT / f"{ep_id}.txt", *([cover] if cover.exists() else [])],
                                     label=episode_stamp(QUEUE / f"{ep_id}.json"))
        except (Exception, SystemExit) as exc:  # keep going; report at the end
            failed.append(f"{ep_id}: {exc}")
            print(f"✗ {ep_id}: {exc}", flush=True)
    if failed:
        print("FAILED:\n  " + "\n  ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
