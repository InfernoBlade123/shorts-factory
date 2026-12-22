"""Which episodes the render workflow re-renders: new ones, and ones changed since their video was made."""
from pipeline.produce import episode_stamp, needs_render


def test_an_episode_without_a_video_needs_one():
    assert needs_render("ep1", "abc", {}, last_commit="2026-01-02T00:00:00Z")


def test_a_video_whose_stamp_matches_is_kept():
    assets = {"ep1": {"label": "abc", "updatedAt": "2026-01-01T00:00:00Z"}}
    assert not needs_render("ep1", "abc", assets, last_commit="2026-01-05T00:00:00Z")


def test_a_video_made_from_an_older_version_is_redone():
    assets = {"ep1": {"label": "old", "updatedAt": "2026-01-09T00:00:00Z"}}
    assert needs_render("ep1", "abc", assets, last_commit="2026-01-01T00:00:00Z")


def test_an_unlabelled_video_older_than_the_last_edit_is_redone():
    # videos uploaded before stamps existed: fall back to comparing times
    assets = {"ep1": {"label": "", "updatedAt": "2026-01-01T12:00:00Z"}}
    assert needs_render("ep1", "abc", assets, last_commit="2026-01-01T14:00:00+00:00")
    assert not needs_render("ep1", "abc", assets, last_commit="2026-01-01T09:00:00Z")
    assert not needs_render("ep1", "abc", assets, last_commit="")  # no history: keep it


def test_the_stamp_follows_the_episode_text(tmp_path):
    p = tmp_path / "ep1.json"
    p.write_text('{"a": 1}')
    first = episode_stamp(p)
    p.write_text('{"a": 2}')
    assert episode_stamp(p) != first and len(first) == 12
