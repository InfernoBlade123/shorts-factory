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
