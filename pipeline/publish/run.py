"""Hourly publisher: if a posting slot is due, post the next episode to every switched-on platform.

python -m pipeline.publish.run [--force] [--dry-run]
Exit code 1 if any platform failed (GitHub then emails you), after saving what did succeed.
"""
import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from ..cover import cover_spec
from ..episode import load_episode
from ..paths import QUEUE, ROOT
from ..posttext import post_texts
from . import instagram, media_host, tiktok, youtube
from .schedule import due_slot, pending_for


def _env(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise RuntimeError(f"missing secret {name}")
    return value


def _youtube(video, texts, pcfg, dry_run, cover=None, cover_ms=1000):
    creds = {} if dry_run else {"client_id": _env("YT_CLIENT_ID"), "client_secret": _env("YT_CLIENT_SECRET"),
                                "refresh_token": _env("YT_REFRESH_TOKEN")}
    r = youtube.post_youtube(video, texts, creds, privacy=pcfg.get("privacy", "public"), dry_run=dry_run,
                             thumbnail=cover)
    return {"id": r["id"], "url": r.get("url"), "thumbnail": r.get("thumbnail")}


def _tiktok(video, texts, pcfg, dry_run, cover=None, cover_ms=1000):
    creds = {} if dry_run else {"client_key": _env("TIKTOK_CLIENT_KEY"), "client_secret": _env("TIKTOK_CLIENT_SECRET"),
                                "refresh_token": _env("TIKTOK_REFRESH_TOKEN")}
    r = tiktok.post_tiktok(video, texts, creds, mode=pcfg.get("mode", "draft"), dry_run=dry_run,
                          cover_ms=cover_ms)
    new = r.get("refresh_token")
    if new and new != creds.get("refresh_token") and not media_host.save_secret("TIKTOK_REFRESH_TOKEN", new):
        print("  ! TikTok issued a new refresh token but BOT_PAT is not set to save it")
    return {"id": r["id"], "status": r.get("status"), "mode": r.get("mode")}


def _instagram(video, texts, pcfg, dry_run, cover=None, cover_ms=1000):
    if dry_run:
        return {"id": instagram.post_instagram("https://example.invalid/v.mp4", texts, {}, dry_run=True)["id"],
                "cover": bool(cover)}
    media_repo = os.environ.get("MEDIA_REPO") or os.environ.get("GITHUB_REPOSITORY", "")
    url = media_host.publish_public(video, media_repo)
    cover_url = media_host.publish_public(cover, media_repo) if cover else None
    try:
        creds = {"access_token": _env("IG_ACCESS_TOKEN"), "user_id": os.environ.get("IG_USER_ID", "me")}
        r = instagram.post_instagram(url, texts, creds, version=pcfg.get("graph_version", "v24.0"), cover_url=cover_url)
    finally:
        media_host.remove_public(video.name, media_repo)
        if cover:
            media_host.remove_public(cover.name, media_repo)
    if r.get("access_token") and r["access_token"] != creds["access_token"]:
        media_host.save_secret("IG_ACCESS_TOKEN", r["access_token"])
    return {"id": r["id"]}


POSTERS = {"youtube": _youtube, "tiktok": _tiktok, "instagram": _instagram}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="post now even if no slot is due")
    ap.add_argument("--dry-run", action="store_true", help="do everything except contact the platforms")
    ap.add_argument("--config", type=Path, default=ROOT / "config" / "publish.json")
    ap.add_argument("--state", type=Path, default=ROOT / "state" / "posted.json")
    ap.add_argument("--episodes", type=Path, default=QUEUE)
    args = ap.parse_args(argv)

    cfg = json.loads(args.config.read_text())
    state = json.loads(args.state.read_text()) if args.state.exists() else {}
    state.setdefault("slots", [])
    state.setdefault("episodes", {})
    now = datetime.now(timezone.utc)

    slot = due_slot(now, cfg, state)
    if not slot and not args.force:
        print("No posting slot due right now.")
        return 0
    enabled = [p for p, c in cfg["platforms"].items() if c.get("enabled")]
    if not enabled:
        print("No platform is switched on in config/publish.json — nothing to do.")
        return 0

    rendered = media_host.list_rendered()
    errors = []
    with tempfile.TemporaryDirectory() as tmp:
        for platform in enabled:
            ep_id = pending_for(platform, rendered, state)
            if not ep_id:
                print(f"{platform}: nothing new to post")
                continue
            print(f"{platform}: posting {ep_id}")
            try:
                ep = load_episode(args.episodes / f"{ep_id}.json")
                video = media_host.fetch_video(ep_id, Path(tmp))
                spec = cover_spec(ep) or {}
                cover = media_host.fetch_cover(ep_id, Path(tmp))
                result = POSTERS[platform](video, post_texts(ep), cfg["platforms"][platform], args.dry_run,
                                           cover=cover, cover_ms=round(float(spec.get("at", 1)) * 1000))
                result["at"] = now.isoformat(timespec="seconds")
                if not args.dry_run:
                    state["episodes"].setdefault(ep_id, {})[platform] = result
                print(f"  ✓ {platform}: {result}")
            except Exception as exc:  # keep going with the other platforms
                errors.append(f"{platform} {ep_id}: {exc}")
                print(f"  ✗ {platform}: {exc}")

    if not args.dry_run:
        if slot:
            state["slots"] = (state["slots"] + [slot])[-200:]
        args.state.write_text(json.dumps(state, indent=2) + "\n")
    if errors:
        print("FAILED:\n  " + "\n  ".join(errors))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
