import pytest

from pipeline.publish import instagram, tiktok, youtube
from tests.fakes import FakeResponse as R
from tests.fakes import FakeSession

TEXTS = {"youtube_title": "T", "youtube_description": "D #shorts", "youtube_tags": ["a"],
         "tiktok_caption": "cap", "instagram_caption": "igcap"}


@pytest.fixture
def video(tmp_path):
    p = tmp_path / "v.mp4"
    p.write_bytes(b"x" * 1000)
    return p


def test_youtube_dry_run_makes_no_calls(video):
    out = youtube.post_youtube(video, TEXTS, {}, dry_run=True)
    assert out["id"] == "dry-run"
    assert out["request"]["status"]["selfDeclaredMadeForKids"] is False


def test_youtube_resumable_upload(video):
    s = FakeSession([
        R(json={"access_token": "AT"}),
        R(headers={"Location": "https://upload.example/u1"}),
        R(json={"id": "vid123"}),
    ])
    creds = {"client_id": "c", "client_secret": "s", "refresh_token": "r"}
    out = youtube.post_youtube(video, TEXTS, creds, privacy="public", session=s)
    assert out["id"] == "vid123"
    assert out["url"] == "https://youtube.com/shorts/vid123"
    _, init_url, init_kw = s.calls[1]
    assert "uploadType=resumable" in init_url
    assert init_kw["json"]["snippet"]["title"] == "T"
    assert init_kw["json"]["status"]["privacyStatus"] == "public"
    assert init_kw["headers"]["X-Upload-Content-Length"] == "1000"
    method, put_url, put_kw = s.calls[2]
    assert method == "PUT" and put_url == "https://upload.example/u1"


def test_youtube_error_raises(video):
    s = FakeSession([R(json={"access_token": "AT"}), R(status=403, json={"error": "quota"})])
    with pytest.raises(RuntimeError):
        youtube.post_youtube(video, TEXTS, {"client_id": "c", "client_secret": "s", "refresh_token": "r"}, session=s)


def test_tiktok_draft_mode_uses_inbox(video):
    s = FakeSession([
        R(json={"access_token": "AT", "refresh_token": "RT2"}),
        R(json={"data": {"publish_id": "p1", "upload_url": "https://up.tiktok/x"}, "error": {"code": "ok"}}),
        R(status=201),
        R(json={"data": {"status": "SEND_TO_USER_INBOX"}, "error": {"code": "ok"}}),
    ])
    creds = {"client_key": "k", "client_secret": "s", "refresh_token": "RT"}
    out = tiktok.post_tiktok(video, TEXTS, creds, mode="draft", session=s, poll_seconds=0)
    assert out["id"] == "p1" and out["status"] == "SEND_TO_USER_INBOX"
    assert out["refresh_token"] == "RT2"
    assert "/inbox/video/init/" in s.calls[1][1]
    assert s.calls[2][2]["headers"]["Content-Range"] == "bytes 0-999/1000"


def test_tiktok_direct_prefers_public(video):
    s = FakeSession([
        R(json={"access_token": "AT", "refresh_token": "RT"}),
        R(json={"data": {"privacy_level_options": ["SELF_ONLY", "PUBLIC_TO_EVERYONE"]}, "error": {"code": "ok"}}),
        R(json={"data": {"publish_id": "p2", "upload_url": "https://up.tiktok/y"}, "error": {"code": "ok"}}),
        R(status=201),
        R(json={"data": {"status": "PUBLISH_COMPLETE"}, "error": {"code": "ok"}}),
    ])
    creds = {"client_key": "k", "client_secret": "s", "refresh_token": "RT"}
    out = tiktok.post_tiktok(video, TEXTS, creds, mode="direct", session=s, poll_seconds=0)
    assert out["status"] == "PUBLISH_COMPLETE"
    body = s.calls[2][2]["json"]
    assert body["post_info"]["privacy_level"] == "PUBLIC_TO_EVERYONE"
    assert body["post_info"]["title"] == "cap"


def test_tiktok_failed_status_raises(video):
    s = FakeSession([
        R(json={"access_token": "AT", "refresh_token": "RT"}),
        R(json={"data": {"publish_id": "p1", "upload_url": "https://up"}, "error": {"code": "ok"}}),
        R(status=201),
        R(json={"data": {"status": "FAILED", "fail_reason": "bad"}, "error": {"code": "ok"}}),
    ])
    with pytest.raises(RuntimeError, match="bad"):
        tiktok.post_tiktok(video, TEXTS, {"client_key": "k", "client_secret": "s", "refresh_token": "RT"},
                           mode="draft", session=s, poll_seconds=0)


def test_instagram_container_poll_publish():
    s = FakeSession([
        R(json={"access_token": "NEW", "expires_in": 5000000}),
        R(json={"id": "c1"}),
        R(json={"status_code": "IN_PROGRESS"}),
        R(json={"status_code": "FINISHED"}),
        R(json={"id": "m1"}),
    ])
    out = instagram.post_instagram("https://host/v.mp4", TEXTS, {"access_token": "OLD", "user_id": "me"},
                                   session=s, poll_seconds=0)
    assert out == {"id": "m1", "access_token": "NEW"}
    create = s.calls[1]
    assert create[1].endswith("/me/media")
    assert create[2]["data"]["media_type"] == "REELS"
    assert create[2]["data"]["video_url"] == "https://host/v.mp4"
    assert create[2]["data"]["access_token"] == "NEW"
    assert s.calls[4][2]["data"]["creation_id"] == "c1"


def test_instagram_container_error_raises():
    s = FakeSession([
        R(status=400, json={"error": "too new"}),   # refresh fails -> keep old token
        R(json={"id": "c1"}),
        R(json={"status_code": "ERROR", "status": "bad video"}),
    ])
    with pytest.raises(RuntimeError, match="bad video"):
        instagram.post_instagram("https://host/v.mp4", TEXTS, {"access_token": "OLD"}, session=s, poll_seconds=0)


def test_youtube_sets_the_thumbnail_after_upload(video, tmp_path):
    thumb = tmp_path / "c.jpg"
    thumb.write_bytes(b"jpg")
    s = FakeSession([
        R(json={"access_token": "AT"}),
        R(headers={"Location": "https://upload.example/u1"}),
        R(json={"id": "vid123"}),
        R(json={"items": []}),
    ])
    creds = {"client_id": "c", "client_secret": "s", "refresh_token": "r"}
    out = youtube.post_youtube(video, TEXTS, creds, session=s, thumbnail=thumb)
    method, url, kw = s.calls[3]
    assert method == "POST" and "thumbnails/set" in url and "videoId=vid123" in url
    assert kw["headers"]["Content-Type"] == "image/jpeg" and out["thumbnail"] == "set"


def test_a_refused_thumbnail_does_not_lose_the_upload(video, tmp_path):
    thumb = tmp_path / "c.jpg"
    thumb.write_bytes(b"jpg")
    s = FakeSession([
        R(json={"access_token": "AT"}),
        R(headers={"Location": "https://upload.example/u1"}),
        R(json={"id": "vid123"}),
        R(status=403, json={"error": "channel not verified"}),
    ])
    creds = {"client_id": "c", "client_secret": "s", "refresh_token": "r"}
    out = youtube.post_youtube(video, TEXTS, creds, session=s, thumbnail=thumb)
    assert out["id"] == "vid123" and out["thumbnail"].startswith("failed")


def test_tiktok_direct_post_uses_the_cover_moment(video):
    s = FakeSession([
        R(json={"access_token": "AT", "refresh_token": "RT"}),
        R(json={"data": {"privacy_level_options": ["PUBLIC_TO_EVERYONE"]}, "error": {"code": "ok"}}),
        R(json={"data": {"publish_id": "p1", "upload_url": "https://up.tiktok/x"}, "error": {"code": "ok"}}),
        R(status=201),
        R(json={"data": {"status": "PUBLISH_COMPLETE"}, "error": {"code": "ok"}}),
    ])
    creds = {"client_key": "k", "client_secret": "s", "refresh_token": "RT"}
    tiktok.post_tiktok(video, TEXTS, creds, mode="direct", session=s, poll_seconds=0, cover_ms=1500)
    assert s.calls[2][2]["json"]["post_info"]["video_cover_timestamp_ms"] == 1500


def test_instagram_reel_gets_the_cover_image():
    s = FakeSession([
        R(json={"access_token": "AT"}),
        R(json={"id": "c1"}),
        R(json={"status_code": "FINISHED"}),
        R(json={"id": "m1"}),
    ])
    instagram.post_instagram("https://x/v.mp4", TEXTS, {"access_token": "AT"}, session=s, poll_seconds=0,
                             cover_url="https://x/c.jpg")
    assert s.calls[1][2]["data"]["cover_url"] == "https://x/c.jpg"
