from pipeline.episode import validate_episode


def test_demo_episode_is_valid(episode):
    assert validate_episode(episode) == []


def test_unknown_place_is_named(episode):
    episode["beats"][0]["at"] = "moon"
    assert any("moon" in e for e in validate_episode(episode))


def test_unknown_cast_member_is_named(episode):
    episode["beats"][0]["who"] = ["ghost"]
    assert any("ghost" in e for e in validate_episode(episode))


def test_unknown_face_is_a_schema_error(episode):
    episode["beats"][0]["face"] = "winking"
    assert any("winking" in e for e in validate_episode(episode))


def test_event_word_must_be_in_the_beat(episode):
    episode["beats"][3]["events"] = [{"word": "banana", "face": "blank"}]
    assert any("banana" in e for e in validate_episode(episode))


def test_too_short_a_story_is_an_error(episode):
    episode["beats"] = episode["beats"][:5]
    assert any("words" in e for e in validate_episode(episode))


def test_unknown_set_is_an_error(episode):
    episode["places"]["street"]["set"] = "spaceStation"
    assert validate_episode(episode)
