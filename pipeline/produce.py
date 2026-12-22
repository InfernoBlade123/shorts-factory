"""Render every queued episode that has no finished video yet, or whose episode file changed since
its video was made, and upload it to the "renders" release (video + posting text).
Used by .github/workflows/produce.yml. Each uploaded video is labelled with a stamp of its episode file.

python -m pipeline.produce            # all new episodes
python -m pipeline.produce ep003-x    # force (re)render of one episode
python -m pipeline.produce --plan     # print todo=<JSON list> for the workflow's job matrix
python -m pipeline.produce --covers [--shard 0/4]   # make the missing cover images only (no video render)
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from .make_episode import make
from .paths import OUT, QUEUE
from .publish import media_host


def episode_stamp(path: Path) -> str:
    """a short fingerprint of an episode file; the video made from it carries it as its label"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


# Videos uploaded before stamps existed were made by the run that checked out this commit (or earlier).
UNSTAMPED_FROM = "4b8ebeff354421f4101d4e20acb521c37dd554a9"


def needs_render(ep_id: str, stamp: str, assets: dict, changed_since_unstamped: bool) -> bool:
    """no video yet, or the video was made from another version of the episode"""
    a = assets.get(ep_id)
    if a is None:
        return True
    if a.get("label"):
        return a["label"] != stamp
    return changed_since_unstamped


def _changed_since(commit: str, path: Path) -> bool:
    """the episode file differs from (or did not exist at) that commit; no history to compare: keep the video"""
    res = subprocess.run(["git", "diff", "--quiet", commit, "--", str(path)], capture_output=True)
    return res.returncode == 1


def covers_todo(queued: list[str], with_spec: set, have: set, shard: tuple[int, int] | None = None) -> list[str]:
    """episodes that have cover text but no cover image on the release; shard (i, n) takes every n-th one"""
    todo = [e for e in queued if e in with_spec and f"{e}-cover.jpg" not in have]
    return todo[shard[0]::shard[1]] if shard else todo


def make_covers(argv: list[str]) -> int:
    from .cover import cover_spec, make_cover
    from .episode import load_episode
    from .make_episode import prepare
    shard = None
    if "--shard" in argv:
        i, n = argv[argv.index("--shard") + 1].split("/")
        shard = (int(i), int(n))
    queued = sorted(p.stem for p in QUEUE.glob("*.json"))
    with_spec = {e for e in queued if cover_spec(load_episode(QUEUE / f"{e}.json"))}
    todo = covers_todo(queued, with_spec, media_host.asset_names(), shard)
    print(f"covers to make: {todo}", flush=True)
    failed = []
    for ep_id in todo:
        try:
            ep, _, _ = prepare(QUEUE / f"{ep_id}.json")
            cover = make_cover(ep)
            media_host.upload_render([cover])
        except (Exception, SystemExit) as exc:
            failed.append(f"{ep_id}: {exc}")
            print(f"✗ {ep_id}: {exc}", flush=True)
    if failed:
        print("FAILED:\n  " + "\n  ".join(failed))
        return 1
    return 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--covers":
        return make_covers(argv[1:])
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
                if needs_render(e, episode_stamp(QUEUE / f"{e}.json"), assets,
                             _changed_since(UNSTAMPED_FROM, QUEUE / f"{e}.json"))]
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
