"""Project paths, in one place."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema" / "episode.schema.json"
SHOW = ROOT / "show" / "show.json"
CAST = ROOT / "show" / "cast.json"
QUEUE = ROOT / "episodes" / "queue"
OUT = ROOT / "out"
ENGINE = ROOT / "engine"
SFX = ENGINE / "sfx"
MUSIC_DIR = ROOT / "assets" / "music"
RECORDINGS = ROOT / "episodes" / "voice"  # the owner's own narration: <episode id>.wav/.m4a/.mp3
MODELS = Path(os.environ.get("KOKORO_DIR", ROOT / ".models"))
