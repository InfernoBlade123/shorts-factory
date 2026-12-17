import pytest

from pipeline.paths import MODELS
from pipeline.voice import clean_for_tts, synthesize_line

has_model = (MODELS / "kokoro-v1.0.int8.onnx").exists()


def test_clean_strips_emoji_and_extra_spaces():
    assert clean_for_tts("lol 😂  ok") == "lol ok"


def test_clean_drops_hash_signs_but_keeps_words():
    assert clean_for_tts("so #blessed!") == "so blessed!"


def test_clean_keeps_numbers_and_punctuation():
    assert clean_for_tts("I paid $250... for THIS?!") == "I paid $250... for THIS?!"


@pytest.mark.skipif(not has_model, reason="voice model not downloaded")
def test_synth_returns_audio():
    audio, sr = synthesize_line("Hey, you're late.", "af_heart", 1.0)
    assert sr == 24000
    assert len(audio) / sr > 0.2
    assert audio.dtype.name == "float32"


@pytest.mark.skipif(not has_model, reason="voice model not downloaded")
def test_emoji_only_line_gives_short_silence():
    audio, sr = synthesize_line("😂😂", "af_heart", 1.0)
    assert 0.3 <= len(audio) / sr <= 0.6
    assert float(abs(audio).max()) == 0.0
