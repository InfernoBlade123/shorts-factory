import numpy as np
import pytest

from pipeline.narrate import narrate, sentences, tokens, trim, word_times
from pipeline.paths import MODELS
from pipeline.voice import SR

has_model = (MODELS / "kokoro-v1.0.int8.onnx").exists()


def test_tokens_skip_punctuation_only_pieces_and_slashes():
    assert tokens("Pop. / A little flame — there!") == ["Pop.", "A", "little", "flame", "there!"]


def test_sentences_split_on_full_stops_and_questions():
    assert sentences("Me? I got a spark. A tiny one!") == ["Me?", "I got a spark.", "A tiny one!"]


def test_trim_cuts_silence_at_both_ends():
    a = np.concatenate([np.zeros(SR), 0.5 * np.sin(np.arange(SR) / 5), np.zeros(SR)]).astype(np.float32)
    t = trim(a)
    assert 0.9 * SR < len(t) < 1.2 * SR


def test_word_times_use_the_pause_at_a_comma():
    tone = (0.5 * np.sin(np.arange(int(0.6 * SR)) / 3)).astype(np.float32)
    audio = np.concatenate([tone, np.zeros(int(0.3 * SR), np.float32), tone])
    times = word_times("Big fires, small fires.", audio)
    assert len(times) == 4
    assert abs(times[2][0] - 0.9) < 0.05  # "small" starts after the silence
    assert all(b > a for a, b in times)


@pytest.mark.skipif(not has_model, reason="voice model not downloaded")
def test_narrate_gives_one_time_per_word_in_order():
    audio, data = narrate("In this world, fire is free. Me? I got a spark.", "am_puck", 1.0)
    words = data["words"]
    assert [w["w"] for w in words] == tokens("In this world, fire is free. Me? I got a spark.")
    assert all(words[i]["t"] < words[i + 1]["t"] for i in range(len(words) - 1))
    assert abs(data["speech_end"] - len(audio) / SR) < 0.5


def test_punch_lines_get_a_longer_pause():
    from pipeline.narrate import SENTENCE_GAP, pause_after
    assert pause_after("Brin from next door got a flame so big, he has to sleep outside.") == SENTENCE_GAP
    assert pause_after("Pop.") > SENTENCE_GAP
    assert pause_after("Was it me?") > SENTENCE_GAP
    assert pause_after("And then\u2026") > pause_after("Pop.")
