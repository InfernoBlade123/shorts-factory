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
    assert 0.75 < sum(lengths) / len(lengths) < 1.3  # the 2026-12 reference cuts about every 0.7 s


def test_pace_setting_lengthens_shots(episode):
    from pipeline.director import direct
    from pipeline.paths import SFX
    _, words = story_for(episode)
    fast = direct(episode, words, str(SFX), "audio/x.wav", pace=1.0)
    slow = direct(episode, words, str(SFX), "audio/x.wav", pace=1.8)
    assert len(slow["shots"]) < len(fast["shots"])


def test_label_event_floats_a_word_over_the_subject(episode):
    import copy
    from pipeline.director import direct
    from pipeline.paths import SFX
    ep = copy.deepcopy(episode)
    beat = next(b for b in ep["beats"] if b.get("who") and b.get("shot", "medium") in ("medium", "close"))
    word = beat["say"].split()[1].strip(".,!?")
    beat.setdefault("events", []).append({"word": word, "label": "Hello"})
    _, words = story_for(episode)
    story = direct(ep, words, str(SFX), "audio/x.wav")
    labels = [v for s in story["shots"] for v in s.get("vfx", []) if v["type"] == "label"]
    assert labels and labels[0]["text"] == "Hello" and labels[0]["pos"][1] > 5


def test_clouds_give_everyone_a_dry_cloud_and_keep_the_subjects_rain_cloud(episode):
    import copy
    from pipeline.director import direct
    from pipeline.paths import SFX
    ep = copy.deepcopy(episode)
    beat = next(b for b in ep["beats"] if b.get("shot") == "group" and len(b.get("who", [])) >= 2)
    beat["fx"] = ["cloud", "clouds"]
    _, words = story_for(episode)
    story = direct(ep, words, str(SFX), "audio/x.wav")
    ranges, _ = beat_ranges(ep)
    b0 = ranges[ep["beats"].index(beat)][0]
    shot = next(s for s in story["shots"] if s["cue"] == b0)
    clouds = [v for v in shot["vfx"] if v["type"] == "cloud"]
    assert len(clouds) == len(shot["actors"])
    assert sum(1 for c in clouds if c.get("rain") == 0) == len(clouds) - 1  # the subject's own cloud still rains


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


def test_world_ambience_plays_only_when_its_file_exists(episode, tmp_path):
    import shutil
    words = fake_words(script_of(episode))
    types = lambda story: {x["type"] for s in story["shots"] for x in s.get("sfx", [])}
    for f in SFX.glob("*.wav"):
        if not f.stem.startswith("amb_"):
            shutil.copy(f, tmp_path / f.name)
    assert not {"amb_day", "amb_night"} & types(direct(episode, words, str(tmp_path), "audio/x.wav"))
    assert {"amb_day", "amb_night"} <= types(direct(episode, words, str(SFX), "audio/x.wav"))


def test_a_beat_with_nobody_in_it_never_cuts_to_a_shot_of_bare_ground(episode):
    """with no actors, the medium/high/close angles aimed at an empty spot and showed only dirt"""
    import copy
    import math
    from pipeline.director import direct
    from pipeline.paths import SFX
    ep = copy.deepcopy(episode)
    beat = next(b for b in ep["beats"] if b.get("who"))
    beat.update({"who": [], "shot": "wide",
                 "say": "The ground shook for a long time. / The sky turned orange and stayed that way all night long."})
    words = fake_words(script_of(ep))
    story = direct(ep, words, str(SFX), "audio/x.wav")
    ranges, _ = beat_ranges(ep)
    b0, b1 = ranges[ep["beats"].index(beat)]
    shots = [s for s in story["shots"] if b0 <= s["cue"] < b1]
    assert len(shots) >= 3  # long enough that the old sequence reached its overhead angle
    for s in shots:
        assert not s.get("actors")
        k = s["camera"]["keys"][0]
        (px, py, pz), (tx, ty, tz) = k["pos"], k["target"]
        assert math.dist((px, pz), (tx, tz)) > 14  # a pulled-back view of the place, not a close look at empty ground
        assert (py - ty) / math.dist((px, pz), (tx, tz)) < 0.5  # never looking steeply down at the dirt


def test_the_field_in_rain_is_a_storm_and_in_golden_light_is_golden():
    from pipeline.director import GOLDEN, look_for
    assert look_for("nightField", "rain")[0] == "RAIN_OVERCAST"
    assert look_for("nightField", "golden")[1] is GOLDEN
    assert look_for("nightField", "night")[0] == "NIGHT_EMBER"


def test_a_label_for_someone_else_turns_a_tight_shot_to_them(episode):
    # the shot that lands on a label's word must show the person the label belongs to
    import copy
    from pipeline.director import direct
    from pipeline.paths import SFX
    ep = copy.deepcopy(episode)
    beat = next(b for b in ep["beats"] if len(b.get("who", [])) >= 2)
    beat["shot"] = "close"
    other = beat["who"][1]
    word = beat["say"].split()[1].strip(".,!?")
    beat["events"] = [{"word": word, "who": other, "label": "Day 9"}]
    _, words = story_for(episode)
    story = direct(ep, words, str(SFX), "audio/x.wav")
    ranges, _ = beat_ranges(ep)
    b0 = ranges[ep["beats"].index(beat)][0]
    shot = max((s for s in story["shots"] if s["cue"] <= b0 + 1), key=lambda s: s["cue"])
    assert any(v["type"] == "label" and v["text"] == "Day 9" for v in shot.get("vfx", []))


def test_nobody_can_stand_on_the_map_set(episode):
    # aerialKingdoms is a bird's-eye map with no people: a beat that puts someone there is an error
    import copy
    from pipeline.director import check_episode
    ep = copy.deepcopy(episode)
    ep["places"]["map"] = {"set": "aerialKingdoms", "time": "day"}
    beat = next(b for b in ep["beats"] if b.get("who"))
    beat["at"] = "map"
    assert any("aerialKingdoms" in e for e in check_episode(ep))
    beat["who"], beat["shot"] = [], "wide"
    beat.pop("events", None)
    assert not any("aerialKingdoms" in e for e in check_episode(ep))
