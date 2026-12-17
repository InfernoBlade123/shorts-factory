"""Project paths, in one place."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema" / "episode.schema.json"
CHARACTERS = ROOT / "show" / "characters.json"
QUEUE = ROOT / "episodes" / "queue"
OUT = ROOT / "out"
RENDERER = ROOT / "renderer"
MUSIC_DIR = ROOT / "assets" / "music"
MODELS = Path(os.environ.get("KOKORO_DIR", ROOT / ".models"))
