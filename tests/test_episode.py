from pipeline.episode import validate_episode


def test_valid_episode_has_no_errors(episode, characters):
    assert validate_episode(episode, characters) == []


def test_unknown_speaker_named_in_error(episode, characters):
    episode["lines"][0]["speaker"] = "bob"
    errors = validate_episode(episode, characters)
    assert any("bob" in e for e in errors)


def test_speaker_not_in_cast_is_error(episode, characters):
    episode["lines"][0]["speaker"] = "zane"
    errors = validate_episode(episode, characters)
    assert any("zane" in e and "cast" in e for e in errors)


def test_cast_member_missing_from_characters(episode, characters):
    episode["cast"] = ["maya", "ghost"]
    errors = validate_episode(episode, characters)
    assert any("ghost" in e for e in errors)


def test_no_lines_is_error(episode, characters):
    episode["lines"] = []
    assert validate_episode(episode, characters)


def test_unknown_set_is_error(episode, characters):
    episode["set"] = "moon"
    assert validate_episode(episode, characters)


def test_emoji_and_numbers_in_text_are_fine(episode, characters):
    episode["lines"][0]["text"] = "I paid $250 for THIS?! 😂 #wow"
    assert validate_episode(episode, characters) == []
