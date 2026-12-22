"""YouTube Shorts upload via the free YouTube Data API v3 (resumable upload).

Needs: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (see scripts/youtube_auth.py).
Until Google audits your API project, uploads are forced to private.
"""
from pathlib import Path

import requests

TOKEN_URL = "https://oauth2.googleapis.com/token"
THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"


def _ok(resp):
    if resp.status_code >= 400:
        raise RuntimeError(f"YouTube error {resp.status_code}: {resp.text[:500]}")
    return resp


def access_token(creds: dict, session=requests) -> str:
    resp = _ok(session.post(TOKEN_URL, data={
        "client_id": creds["client_id"], "client_secret": creds["client_secret"],
        "refresh_token": creds["refresh_token"], "grant_type": "refresh_token",
    }, timeout=30))
    return resp.json()["access_token"]


def post_youtube(video: Path, texts: dict, creds: dict, privacy: str = "public",
                 dry_run: bool = False, session=requests, thumbnail: Path | None = None) -> dict:
    body = {
        "snippet": {
            "title": texts["youtube_title"],
            "description": texts["youtube_description"],
            "tags": texts.get("youtube_tags", []),
            "categoryId": "24",  # Entertainment
        },
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    if dry_run:
        return {"id": "dry-run", "request": body, "thumbnail": str(thumbnail) if thumbnail else None}
    token = access_token(creds, session)
    size = Path(video).stat().st_size
    init = _ok(session.post(UPLOAD_URL, json=body, timeout=60, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4",
        "X-Upload-Content-Length": str(size),
    }))
    location = init.headers["Location"]
    with open(video, "rb") as fh:
        done = _ok(session.put(location, data=fh.read(), timeout=600, headers={
            "Authorization": f"Bearer {token}", "Content-Type": "video/mp4",
        }))
    vid = done.json()["id"]
    out = {"id": vid, "url": f"https://youtube.com/shorts/{vid}"}
    if thumbnail:  # needs a phone-verified channel; a refusal never loses the upload
        resp = session.post(f"{THUMB_URL}?videoId={vid}", data=Path(thumbnail).read_bytes(), timeout=120,
                            headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg"})
        out["thumbnail"] = "set" if resp.status_code < 400 else f"failed {resp.status_code}: {resp.text[:200]}"
    return out
