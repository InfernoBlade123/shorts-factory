"""Which episodes the render workflow re-renders: new ones, and ones changed since their video was made."""
from pipeline.produce import episode_stamp, needs_render


def test_an_episode_without_a_video_needs_one():
    assert needs_render("ep1", "abc", {}, changed_since_unstamped=False)


def test_a_video_whose_stamp_matches_is_kept():
    assets = {"ep1": {"label": "abc", "updatedAt": "2026-01-01T00:00:00Z"}}
    assert not needs_render("ep1", "abc", assets, changed_since_unstamped=True)


def test_a_video_made_from_an_older_version_is_redone():
    assets = {"ep1": {"label": "old", "updatedAt": "2026-01-09T00:00:00Z"}}
    assert needs_render("ep1", "abc", assets, changed_since_unstamped=False)


def test_an_unlabelled_video_is_redone_only_if_the_episode_changed_since_it_was_made():
    # videos uploaded before stamps: made from the commit the old render run checked out
    assets = {"ep1": {"label": "", "updatedAt": "2026-01-01T12:00:00Z"}}
    assert needs_render("ep1", "abc", assets, changed_since_unstamped=True)
    assert not needs_render("ep1", "abc", assets, changed_since_unstamped=False)


def test_the_stamp_follows_the_episode_text(tmp_path):
    p = tmp_path / "ep1.json"
    p.write_text('{"a": 1}')
    first = episode_stamp(p)
    p.write_text('{"a": 2}')
    assert episode_stamp(p) != first and len(first) == 12


def test_covers_are_made_only_where_missing_and_split_across_machines():
    from pipeline.produce import covers_todo
    queued = ["ep1", "ep2", "ep3", "ep4", "ep5"]
    have = {"ep2-cover.jpg", "ep1.mp4"}
    with_spec = {"ep1", "ep2", "ep3", "ep5"}
    assert covers_todo(queued, with_spec, have) == ["ep1", "ep3", "ep5"]
    parts = [covers_todo(queued, with_spec, have, shard=(i, 2)) for i in range(2)]
    assert sorted(parts[0] + parts[1]) == ["ep1", "ep3", "ep5"] and parts[0] and parts[1]
