import numpy as np

from pipeline.timeline import FPS, build_timeline

SR = 24000


def tone(seconds, amp=0.5):
    t = np.arange(int(seconds * SR)) / SR
    return (amp * np.sin(2 * np.pi * 220 * t)).astype(np.float32)


def test_line_frames_follow_lead_gap_and_tail(episode, characters):
    tl = build_timeline(episode, characters, [tone(1.0), tone(2.0)], SR)
    a, b = tl["lines"]
    assert a["startFrame"] == 9            # 0.3 s lead-in
    assert a["endFrame"] == 39             # 1.3 s
    assert b["startFrame"] == round(1.55 * FPS)
    assert b["endFrame"] == round(3.55 * FPS)
    assert tl["durationInFrames"] == round(5.05 * FPS)
    assert tl["audio"]["starts"] == [0.3, 1.55]


def test_words_cover_line_exactly(episode, characters):
    tl = build_timeline(episode, characters, [tone(1.0), tone(2.0)], SR)
    for line in tl["lines"]:
        words = line["words"]
        assert [w["text"] for w in words] == line["text"].split()
        assert words[0]["startFrame"] == line["startFrame"]
        assert words[-1]["endFrame"] == line["endFrame"]
        for w1, w2 in zip(words, words[1:]):
            assert w1["endFrame"] == w2["startFrame"]


def test_mouth_arrays_match_duration_and_only_move_when_speaking(episode, characters):
    tl = build_timeline(episode, characters, [tone(1.0), tone(2.0)], SR)
    n = tl["durationInFrames"]
    assert set(tl["mouth"]) == {"maya", "dev"}
    assert all(len(v) == n for v in tl["mouth"].values())
    assert max(tl["mouth"]["maya"][9:39]) > 0.5
    assert max(tl["mouth"]["dev"][9:39]) == 0
    assert max(tl["mouth"]["maya"][50:]) == 0


def test_cast_carries_look(episode, characters):
    tl = build_timeline(episode, characters, [tone(1.0), tone(2.0)], SR)
    assert [c["id"] for c in tl["cast"]] == ["maya", "dev"]
    assert tl["cast"][0]["colors"]["shirt"] == characters["maya"]["colors"]["shirt"]
    assert tl["width"] == 1080 and tl["height"] == 1920 and tl["fps"] == 30
