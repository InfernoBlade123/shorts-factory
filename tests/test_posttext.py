import json

from pipeline.cover import lines
from pipeline.posttext import post_texts, posting_pack
from pipeline.paths import ROOT

FIXTURE = ROOT / "tests" / "fixtures" / "ep900-demo-spark.json"


def demo():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_shorts_hashtag_appears_once_on_youtube_and_never_on_tiktok_or_instagram():
    ep = demo()
    ep["hashtags"] = ["#story", "#shorts"]
    t = post_texts(ep)
    assert t["youtube_description"].lower().count("#shorts") == 1
    assert "#shorts" not in t["tiktok_caption"].lower() and "#shorts" not in t["instagram_caption"].lower()
    ep["hashtags"] = ["#story"]
    assert post_texts(ep)["youtube_description"].endswith("#story #shorts")


def test_platform_captions_and_pinned_comment_come_from_the_episode_when_given():
    ep = demo()
    ep["posts"].update(tiktok_caption="Short and chatty.", instagram_caption="First line\n\nMore.",
                       pinned_comment="What would you do?", cover={"at": 3, "text": "Big words"})
    t = post_texts(ep)
    assert t["tiktok_caption"].startswith("Short and chatty.")
    assert t["instagram_caption"].startswith("First line\n\nMore.")
    pack = posting_pack(ep)
    assert "What would you do?" in pack and "the frame at 3 s" in pack and "not made for kids" in pack
    assert "## YouTube Shorts" in pack and "## TikTok" in pack and "## Instagram Reels" in pack


def test_without_extras_the_captions_fall_back_to_title_and_description():
    ep = demo()
    t = post_texts(ep)
    assert t["tiktok_caption"].startswith(ep["title"]) and t["pinned_comment"] == ""


def test_cover_text_splits_long_lines_in_two_near_the_middle():
    assert lines("short") == ["SHORT"]
    assert lines("Mine never stops raining") == ["MINE NEVER", "STOPS RAINING"]
    assert lines("") == []
