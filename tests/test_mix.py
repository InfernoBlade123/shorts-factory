import numpy as np

from pipeline.mix import mix_audio
from pipeline.music import default_music

SR = 24000


def test_mix_length_matches_total():
    voice = np.full(SR, 0.5, dtype=np.float32)
    out = mix_audio([voice], [0.5], 3.0, None, SR)
    assert len(out) == 3 * SR
    assert out[int(0.6 * SR)] == 0.5 and out[int(0.2 * SR)] == 0


def test_music_ducks_under_speech():
    voice = np.zeros(SR, dtype=np.float32)  # silent "speech" so we measure only music
    music = np.full(4 * SR, 1.0, dtype=np.float32)
    out = mix_audio([voice], [2.0], 4.0, music, SR)
    assert abs(out[int(0.5 * SR)] - 0.25) < 0.01
    assert abs(out[int(2.5 * SR)] - 0.08) < 0.01


def test_short_music_loops_to_fill():
    music = np.ones(SR, dtype=np.float32)
    out = mix_audio([], [], 3.0, music, SR)
    assert out[int(2.5 * SR)] > 0


def test_default_music_is_quiet_and_right_length():
    m = default_music(5.0, SR, "chill")
    assert len(m) == 5 * SR
    assert 0.05 < float(np.abs(m).max()) <= 1.0
