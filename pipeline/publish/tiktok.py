"""TikTok upload via the free Content Posting API.

mode="draft":  video lands in the creator's TikTok inbox; you tap Post in the app.
mode="direct": posts straight away (public only after TikTok audits your app).
Needs: TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REFRESH_TOKEN (see scripts/tiktok_auth.py).
"""
import time
from pathlib import Path

import requests

API = "https://open.tiktokapis.com/v2"
MAX_SINGLE_CHUNK = 64 * 1024 * 1024
DONE = {"PUBLISH_COMPLETE", "SEND_TO_USER_INBOX"}


def _ok(resp, what):
    if resp.status_code >= 400:
        raise RuntimeError(f"TikTok {what} error {resp.status_code}: {resp.text[:500]}")
    data = resp.json() if resp.status_code != 201 and resp.text else {}
    err = (data.get("error") or {}).get("code", "ok") if isinstance(data, dict) else "ok"
    if err != "ok":
        raise RuntimeError(f"TikTok {what} error: {data.get('error')}")
    return data


def refresh(creds: dict, session=requests) -> dict:
    resp = session.post(f"{API}/oauth/token/", timeout=30, data={
        "client_key": creds["client_key"], "client_secret": creds["client_secret"],
        "grant_type": "refresh_token", "refresh_token": creds["refresh_token"],
    }, headers={"Content-Type": "application/x-www-form-urlencoded"})
    data = _ok(resp, "token")
    if "access_token" not in data:
        raise RuntimeError(f"TikTok token refresh failed: {data}")
    return data


def post_tiktok(video: Path, texts: dict, creds: dict, mode: str = "draft", dry_run: bool = False,
                session=requests, poll_seconds: float = 5, max_polls: int = 60, cover_ms: int = 1000) -> dict:
    """cover_ms: the moment TikTok uses as the cover (direct posts; in draft mode you pick it in the app)"""
    size = Path(video).stat().st_size
    if size > MAX_SINGLE_CHUNK:
        raise RuntimeError(f"video is {size} bytes; single-chunk upload supports up to 64 MB")
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}
    if dry_run:
        return {"id": "dry-run", "mode": mode, "source_info": source}
    tok = refresh(creds, session)
    auth = {"Authorization": f"Bearer {tok['access_token']}", "Content-Type": "application/json; charset=UTF-8"}

    if mode == "direct":
        info = _ok(session.post(f"{API}/post/publish/creator_info/query/", headers=auth, json={}, timeout=30),
                   "creator_info")["data"]
        options = info.get("privacy_level_options", [])
        privacy = "PUBLIC_TO_EVERYONE" if "PUBLIC_TO_EVERYONE" in options else (options or ["SELF_ONLY"])[0]
        body = {"post_info": {"title": texts["tiktok_caption"], "privacy_level": privacy,
                              "disable_duet": False, "disable_comment": False, "disable_stitch": False,
                              "video_cover_timestamp_ms": int(cover_ms)},
                "source_info": source}
        init = _ok(session.post(f"{API}/post/publish/video/init/", headers=auth, json=body, timeout=30), "init")
    else:
        init = _ok(session.post(f"{API}/post/publish/inbox/video/init/", headers=auth,
                                json={"source_info": source}, timeout=30), "init")
    publish_id, upload_url = init["data"]["publish_id"], init["data"]["upload_url"]

    with open(video, "rb") as fh:
        up = session.put(upload_url, data=fh.read(), timeout=600, headers={
            "Content-Type": "video/mp4", "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}",
        })
    if up.status_code >= 400:
        raise RuntimeError(f"TikTok upload error {up.status_code}: {up.text[:300]}")

    status = "PROCESSING_UPLOAD"
    for _ in range(max_polls):
        data = _ok(session.post(f"{API}/post/publish/status/fetch/", headers=auth,
                                json={"publish_id": publish_id}, timeout=30), "status")["data"]
        status = data.get("status", "")
        if status in DONE:
            break
        if status == "FAILED":
            raise RuntimeError(f"TikTok post failed: {data.get('fail_reason')}")
        time.sleep(poll_seconds)
    return {"id": publish_id, "mode": mode, "status": status, "refresh_token": tok.get("refresh_token")}
