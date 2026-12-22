import json

from pipeline.publish import run


def _setup(tmp_path, monkeypatch, episode, enabled=("youtube", "tiktok")):
    renders = tmp_path / "renders"
    renders.mkdir()
    eps = tmp_path / "eps"
    eps.mkdir()
    cfg = {"timezone": "UTC", "slots": ["00:00"], "window_hours": 24,
           "platforms": {p: {"enabled": p in enabled} for p in ("youtube", "tiktok", "instagram")}}
    (tmp_path / "cfg.json").write_text(json.dumps(cfg))
    (tmp_path / "state.json").write_text(json.dumps({"slots": [], "episodes": {}}))
    (eps / f"{episode['id']}.json").write_text(json.dumps(episode))
    monkeypatch.setenv("LOCAL_RENDERS", str(renders))
    args = ["--config", str(tmp_path / "cfg.json"), "--state", str(tmp_path / "state.json"), "--episodes", str(eps)]
    return renders, args


def test_nothing_rendered_exits_zero(tmp_path, monkeypatch, episode):
    _, args = _setup(tmp_path, monkeypatch, episode)
    assert run.main(args) == 0
    state = json.loads((tmp_path / "state.json").read_text())
    assert state["episodes"] == {} and len(state["slots"]) == 1


def test_one_platform_failing_still_records_the_other(tmp_path, monkeypatch, episode):
    renders, args = _setup(tmp_path, monkeypatch, episode)
    (renders / f"{episode['id']}.mp4").write_bytes(b"x")

    def boom(*a, **k):
        raise RuntimeError("quota exceeded")

    monkeypatch.setitem(run.POSTERS, "youtube", boom)
    monkeypatch.setitem(run.POSTERS, "tiktok", lambda *a, **k: {"id": "p1"})
    assert run.main(args) == 1
    state = json.loads((tmp_path / "state.json").read_text())
    assert "tiktok" in state["episodes"][episode["id"]]
    assert "youtube" not in state["episodes"][episode["id"]]


def test_second_run_in_same_slot_posts_nothing(tmp_path, monkeypatch, episode):
    renders, args = _setup(tmp_path, monkeypatch, episode)
    (renders / f"{episode['id']}.mp4").write_bytes(b"x")
    calls = []
    monkeypatch.setitem(run.POSTERS, "youtube", lambda *a, **k: calls.append(1) or {"id": "y"})
    monkeypatch.setitem(run.POSTERS, "tiktok", lambda *a, **k: {"id": "t"})
    assert run.main(args) == 0
    assert run.main(args) == 0
    assert len(calls) == 1


def test_dry_run_changes_no_state(tmp_path, monkeypatch, episode):
    renders, args = _setup(tmp_path, monkeypatch, episode)
    (renders / f"{episode['id']}.mp4").write_bytes(b"x")
    assert run.main(args + ["--dry-run"]) == 0
    state = json.loads((tmp_path / "state.json").read_text())
    assert state == {"slots": [], "episodes": {}}
