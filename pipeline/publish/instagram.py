"""Instagram Reels via the free Instagram API (Instagram Login, professional account).

Instagram downloads the video itself, so it needs a public URL (see media_host.py).
Needs: IG_ACCESS_TOKEN (long-lived, 60 days, refreshed every run), optional IG_USER_ID (default "me").
"""
import time

import requests


def _base(version: str) -> str:
    return f"https://graph.instagram.com/{version}"


def _ok(resp, what):
    if resp.status_code >= 400:
        raise RuntimeError(f"Instagram {what} error {resp.status_code}: {resp.text[:500]}")
    return resp.json()


def refresh_token(token: str, session=requests) -> str:
    """Extends a long-lived token's life; on failure keep using the current one."""
    resp = session.get("https://graph.instagram.com/refresh_access_token",
                       params={"grant_type": "ig_refresh_token", "access_token": token}, timeout=30)
    if resp.status_code >= 400:
        return token
    return resp.json().get("access_token", token)


def post_instagram(video_url: str, texts: dict, creds: dict, version: str = "v24.0", dry_run: bool = False,
                   session=requests, poll_seconds: float = 10, max_polls: int = 60, cover_url: str | None = None) -> dict:
    user = creds.get("user_id") or "me"
    if dry_run:
        return {"id": "dry-run", "video_url": video_url}
    token = refresh_token(creds["access_token"], session)
    base = _base(version)
    data = {"media_type": "REELS", "video_url": video_url, "caption": texts["instagram_caption"],
            "share_to_feed": "true", "access_token": token}
    if cover_url:
        data["cover_url"] = cover_url
    container = _ok(session.post(f"{base}/{user}/media", timeout=60, data=data), "create")["id"]
    for _ in range(max_polls):
        st = _ok(session.get(f"{base}/{container}", timeout=30,
                             params={"fields": "status_code,status", "access_token": token}), "status")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Instagram processing failed: {st.get('status')}")
        time.sleep(poll_seconds)
    else:
        raise RuntimeError("Instagram processing timed out")
    media = _ok(session.post(f"{base}/{user}/media_publish", timeout=60,
                             data={"creation_id": container, "access_token": token}), "publish")["id"]
    return {"id": media, "access_token": token}
