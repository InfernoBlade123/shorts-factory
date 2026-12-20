"""Writes schema/episode.schema.json from the director's vocabulary, so the two never disagree.
python -m pipeline.schema_gen   (tests/test_director.py checks the file is up to date)"""
import json

from .director import EVENT_FX, FACES, FX, GESTURES, MOODS, SETS, SHAKES, SHOTS, TIMES
from .paths import SCHEMA


def schema() -> dict:
    sound = {"type": "string", "pattern": "^[a-z_]+$"}
    event = {"type": "object", "required": ["word"], "additionalProperties": False, "properties": {
        "word": {"type": "string", "description": "a word this beat says; the event happens as it is spoken"},
        "n": {"type": "integer", "minimum": 1, "description": "which occurrence of the word (default 1)"},
        "who": {"type": "string", "description": "who it happens to (default: the subject)"},
        "face": {"enum": FACES}, "gesture": {"enum": GESTURES}, "fx": {"enum": EVENT_FX},
        "shake": {"enum": SHAKES}, "sound": sound,
        "label": {"type": "string", "minLength": 1, "maxLength": 14,
                  "description": "a big red word that pops up over their head and stays for the rest of the beat"}}}
    beat = {"type": "object", "required": ["say", "at"], "additionalProperties": False, "properties": {
        "say": {"type": "string", "minLength": 1, "maxLength": 400, "description": "narration; '/' forces an extra cut"},
        "at": {"type": "string", "description": "a key of places"},
        "shot": {"enum": SHOTS},
        "who": {"type": "array", "maxItems": 6, "items": {"type": "string"},
                "description": "cast keys; the first is the subject"},
        "face": {"enum": FACES}, "others": {"enum": FACES}, "gesture": {"enum": GESTURES},
        "talk": {"type": "boolean", "description": "the subject's mouth moves with the words"},
        "crowd": {"enum": MOODS}, "fx": {"type": "array", "items": {"enum": FX}},
        "sound": sound, "whip": {"type": "boolean"},
        "events": {"type": "array", "maxItems": 6, "items": event}}}
    place = {"type": "object", "required": ["set"], "additionalProperties": False, "properties": {
        "set": {"enum": SETS}, "time": {"enum": TIMES},
        "setParams": {"type": "object", "description": "optional engine set overrides"}}}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Episode (a narrated world story)",
        "description": "The narration is every beat's 'say' joined together; pipeline/director.py turns beats into shots.",
        "type": "object",
        "required": ["id", "title", "cast", "places", "beats", "hashtags", "posts"],
        "additionalProperties": False,
        "properties": {
            "id": {"type": "string", "pattern": "^ep[0-9]{3,4}-[a-z0-9-]+$"},
            "title": {"type": "string", "minLength": 3, "maxLength": 60},
            "voice": {"type": "string", "pattern": "^[a-z]{2}_[a-z]+$"},
            "speed": {"type": "number", "minimum": 0.8, "maximum": 1.3},
            "music": {"enum": ["pad", "chill", "tense", "funny", "sad", "none"]},
            "length": {"enum": ["short", "1min", "2min", "3min"],
                       "description": "length preset from show/show.json; default is show.json 'length'"},
            "names": {"type": "array", "items": {"type": "string"}},
            "loud": {"type": "array", "items": {"type": "string"}},
            "cast": {"type": "object", "minProperties": 1, "maxProperties": 12,
                     "propertyNames": {"pattern": "^[a-z][a-zA-Z0-9_]*$"},
                     "additionalProperties": {"type": "object"}},
            "places": {"type": "object", "minProperties": 1, "maxProperties": 10, "additionalProperties": place},
            "beats": {"type": "array", "minItems": 3, "maxItems": 80, "items": beat},
            "hashtags": {"type": "array", "maxItems": 8, "items": {"type": "string", "pattern": "^#[A-Za-z0-9_]+$"}},
            "posts": {"type": "object", "required": ["youtube_title", "description"], "additionalProperties": False,
                      "properties": {"youtube_title": {"type": "string", "minLength": 3, "maxLength": 100},
                                     "description": {"type": "string", "maxLength": 2000},
                                     "tiktok_caption": {"type": "string", "maxLength": 1500,
                                                        "description": "TikTok text before the hashtags; default: title + description"},
                                     "instagram_caption": {"type": "string", "maxLength": 1500,
                                                           "description": "Instagram text before the hashtags; default: title + description"},
                                     "pinned_comment": {"type": "string", "maxLength": 300,
                                                        "description": "a question the story raises, posted and pinned by the owner"},
                                     "cover": {"type": "object", "required": ["at"], "additionalProperties": False,
                                               "description": "the cover image (pipeline/cover.py): a frame drawn without captions, plus optional text",
                                               "properties": {"at": {"type": "number", "minimum": 0, "description": "seconds into the video"},
                                                              "text": {"type": "string", "maxLength": 32},
                                                              "y": {"type": "number", "minimum": 0.05, "maximum": 0.8,
                                                                    "description": "top of the text, as a share of the height (default 0.18)"}}}}},
        },
    }


def text() -> str:
    return json.dumps(schema(), indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    SCHEMA.write_text(text(), encoding="utf-8")
    print(f"wrote {SCHEMA}")
