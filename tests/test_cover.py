"""Which cover (thumbnail) an episode gets."""
from pipeline.cover import cover_spec, pick_moment


def test_the_episode_own_cover_wins():
    ep = {"id": "ep1", "posts": {"cover": {"at": 9, "text": "Mine", "y": 0.6}}}
    assert cover_spec(ep, {"ep1": "Other"}) == {"at": 9, "text": "Mine", "y": 0.6}


def test_cover_text_from_the_table_leaves_the_moment_to_the_episode():
    assert cover_spec({"id": "ep1", "posts": {}}, {"ep1": "LOST: ONE MAN"}) == {"text": "LOST: ONE MAN", "y": 0.17}


def test_a_table_entry_can_pick_its_own_moment():
    spec = cover_spec({"id": "ep1"}, {"ep1": {"text": "Hi", "at": 20}})
    assert spec == {"at": 20, "text": "Hi", "y": 0.17}


def test_no_cover_anywhere():
    assert cover_spec({"id": "ep1", "posts": {}}, {}) is None


def _beat(shot, who, face):
    return {"shot": shot, "who": who, "face": face}


def test_the_moment_is_the_narrators_first_strong_close_up():
    ep = {"beats": [_beat("wide", [], "neutralTalk"), _beat("close", ["me"], "deadpan"),
                    _beat("close", ["bob"], "scream"), _beat("close", ["me"], "hollowShock")]
          + [_beat("wide", [], "calm")] * 6}
    shots = [{"id": "001_b1", "cue": 0}, {"id": "002_b2", "cue": 2}, {"id": "003_b3", "cue": 4},
             {"id": "004_b4", "cue": 6}, {"id": "005_b4", "cue": 7}]
    words = [{"t": i * 0.5} for i in range(10)]
    assert pick_moment(ep, shots, words) == 3.0 + 0.6


def test_without_a_strong_close_up_any_close_up_of_the_narrator_will_do():
    ep = {"beats": [_beat("wide", [], "neutralTalk"), _beat("close", ["me"], "deadpan")]}
    shots = [{"id": "001_b1", "cue": 0}, {"id": "002_b2", "cue": 3}]
    assert pick_moment(ep, shots, [{"t": i * 1.0} for i in range(5)]) == 3.0 + 0.6
    assert pick_moment({"beats": [_beat("wide", [], "calm")]}, shots, [{"t": 0.0}]) == 1.5
