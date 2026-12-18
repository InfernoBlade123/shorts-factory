import json

from pipeline import make_episode


def test_frame_count_sums_the_shots(tmp_path):
    (tmp_path / "final.json").write_text(json.dumps({"shots": {"shots": [{"frames": 40}, {"frames": 62}]}}))
    assert make_episode.frame_count(tmp_path) == 102


def test_progress_reads_the_last_counter(tmp_path):
    log = tmp_path / "part0.log"
    log.write_text("Bundling\rRendered 3/50, time remaining: 1m\rRendered 17/50, time remaining: 40s\r")
    assert make_episode._rendered(log) == 17
    assert make_episode._rendered(tmp_path / "missing.log") == 0


def test_one_tab_per_browser_when_asked(monkeypatch):
    monkeypatch.delenv("REMOTION_CONCURRENCY", raising=False)
    assert "--concurrency=1" in make_episode.remotion_flags(1)


def _clip(path, frames):
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=64x64:rate=30",
                    "-frames:v", str(frames), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)


def test_join_parts_keeps_every_frame(tmp_path):
    a, b = tmp_path / "a.mp4", tmp_path / "b.mp4"
    _clip(a, 12)
    _clip(b, 7)
    make_episode.join_parts([a, b], tmp_path / "v.mp4", 19)
    assert (tmp_path / "v.mp4").stat().st_size > 0


def test_join_parts_notices_lost_frames(tmp_path):
    import pytest
    a = tmp_path / "a.mp4"
    _clip(a, 5)
    with pytest.raises(RuntimeError, match="5 frames, expected 6"):
        make_episode.join_parts([a], tmp_path / "v.mp4", 6)


def test_bitrate_keeps_long_videos_under_the_upload_limit():
    for seconds in (60, 97, 140, 175):
        kbps = int(make_episode.video_rate(seconds)[1].rstrip("k"))
        assert kbps <= 3500
        assert (kbps + 160) * seconds / 8000 < 62  # MB, video + audio


def test_voice_comes_from_the_episode_else_the_pool():
    from pipeline.make_episode import pick_voice
    show = {"voice": "af_heart", "voices": ["am_fenrir", "af_heart", "af_bella"]}
    assert pick_voice({"id": "ep001-x", "voice": "bm_george"}, show) == "bm_george"
    picked = {pick_voice({"id": f"ep{i:03d}-x"}, show) for i in range(30)}
    assert picked == set(show["voices"])
    assert pick_voice({"id": "ep007-y"}, show) == pick_voice({"id": "ep007-y"}, show)
    assert pick_voice({"id": "ep001-x"}, {"voice": "am_puck"}) == "am_puck"


def test_an_owner_recording_is_found_by_episode_id(tmp_path):
    from pipeline.make_episode import recording_for
    assert recording_for("ep001-x", tmp_path) is None
    (tmp_path / "ep001-x.m4a").write_bytes(b"")
    assert recording_for("ep001-x", tmp_path) == tmp_path / "ep001-x.m4a"
    assert recording_for("ep002-y", tmp_path) is None


def test_every_mood_has_a_music_track_and_the_show_has_a_default():
    from pipeline.make_episode import load_show
    from pipeline.music import user_track
    for mood in ("chill", "tense", "funny", "sad"):
        assert user_track(mood, "ep001-x") is not None, mood
    assert load_show()["music"] in ("chill", "tense", "funny", "sad")


def test_render_scale_comes_from_the_environment(tmp_path, monkeypatch):
    import json
    from pipeline.make_episode import render_props
    project = tmp_path / "ep001-x"
    project.mkdir()
    (project / "final.json").write_text(json.dumps({"shots": {}, "captions": []}), encoding="utf-8")
    monkeypatch.delenv("RENDER_SCALE", raising=False)
    assert render_props(project) == "projects/ep001-x/final.json"
    monkeypatch.setenv("RENDER_SCALE", "1")
    assert render_props(project) == "projects/ep001-x/final-render.json"
    assert json.loads((project / "final-render.json").read_text(encoding="utf-8"))["scale"] == 1.0
