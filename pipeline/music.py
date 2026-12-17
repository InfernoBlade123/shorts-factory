"""Background music. By default the engine's mixer synthesises a soft, drumless pad (the style's music bed).
Put your own royalty-free tracks in assets/music/<mood>/ to use them instead; one is picked per episode."""
import hashlib
from pathlib import Path

from .paths import MUSIC_DIR

AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}


def user_track(mood: str, episode_id: str, music_dir: Path = MUSIC_DIR) -> Path | None:
    folder = music_dir / mood
    tracks = sorted(t for t in folder.glob("*.*") if t.suffix.lower() in AUDIO) if folder.is_dir() else []
    if not tracks:
        return None
    return tracks[int(hashlib.sha1(episode_id.encode()).hexdigest(), 16) % len(tracks)]
