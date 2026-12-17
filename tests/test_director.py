from pipeline import schema_gen
from pipeline.director import FPS, beat_ranges, direct, plan_cuts, script_of
from pipeline.paths import SCHEMA, SFX

from .conftest import fake_words


def story_for(episode):
    words = fake_words(script_of(episode))
    return direct(episode, words, str(SFX), "audio/x.wav"), words


def test_schema_file_matches_the_director_vocabulary():
    assert SCHEMA.read_text(encoding="utf-8") == schema_gen.text()


def test_every_beat_starts_a_shot_and_cues_increase(episode):
    story, words = story_for(episode)
    cues = [s["cue"] for s in story["shots"]]
    assert cues[0] == 0 and cues == sorted(set(cues))
    starts = {b0 for b0, _ in beat_ranges(episode)[0]}
    assert starts <= set(cues)


def test_slash_forces_a_cut(episode):
    ranges, forced = beat_ranges(episode)
    assert forced  # the demo uses "/" in a few beats
    story, _ = story_for(episode)
    assert forced <= {s["cue"] for s in story["shots"]}


def test_shot_lengths_suit_the_style(episode):
    story, words = story_for(episode)
    t = [words[s["cue"]]["t"] for s in story["shots"]] + [words[-1]["end"]]
    lengths = [b - a for a, b in zip(t, t[1:])]
    assert min(lengths) >= 0.35
    assert 1.1 < sum(lengths) / len(lengths) < 2.0


def test_picture_is_vertical(episode):
    story, _ = story_for(episode)
    assert (story["width"], story["height"]) == (720, 1280)


def test_event_face_lands_on_its_word(episode):
    story, words = story_for(episode)
    beat = next(b for b in episode["beats"] if b["say"].startswith("Brin from next door"))
    wi = next(i for i, w in enumerate(words) if w["w"] == "outside.")
    shot = [s for s in story["shots"] if s["cue"] <= wi][-1]
    assert {"word": wi, "v": "deadpan"} in shot["actors"][0]["faces"]
    assert beat["who"][0] == shot["actors"][0]["character"]


def test_flame_event_appears_on_its_word(episode):
    story, words = story_for(episode)
    wi = next(i for i, w in enumerate(words) if w["w"] == "Pop.")
    shot = next(s for s in story["shots"] if s["cue"] == wi)
    flames = [v for v in shot["vfx"] if v["type"] == "flame" and "appear" in v]
    assert flames and flames[0]["appear"] == 0


def test_sounds_only_use_files_that_exist(episode):
    story, _ = story_for(episode)
    for s in story["shots"]:
        for x in s.get("sfx", []):
            assert x["type"] in ("hit", "whoosh") or (SFX / f"{x['type']}.wav").exists()


def test_no_private_keys_leak_into_the_story(episode):
    story, _ = story_for(episode)
    for s in story["shots"]:
        for v in s.get("vfx", []):
            assert not any(k.startswith("_") for k in v)


def test_long_sentence_is_split(episode):
    words = fake_words("one two three four five six seven eight nine ten eleven twelve thirteen fourteen.")
    cuts = plan_cuts([(0, len(words))], set(), words)
    assert len(cuts) >= 2
    assert all(round(words[c]["t"] * FPS) >= 0 for c in cuts)
