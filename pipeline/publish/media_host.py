"""Where finished videos live: GitHub Releases (free, not counted against repo storage).

- Release "renders" in this repo holds <id>.mp4 + <id>.txt (posting pack) for every episode.
- Instagram needs a public link, so before an Instagram post the video is put on release
  "ig-media" of MEDIA_REPO (a public repo; can be this repo if it is public) and removed after.
Set LOCAL_RENDERS=<folder> to use a local folder instead (testing / running on your own PC).
"""
import json
import os
import subprocess
from pathlib import Path

RENDERS_TAG = "renders"
IG_TAG = "ig-media"
RENDERS_NOTES = "Finished videos + posting text. Download from here for manual scheduling."


def _gh(*args: str, check: bool = True, bot: bool = False) -> subprocess.CompletedProcess:
    """Run the GitHub CLI. bot=True uses BOT_PAT (needed to write to another repo or to secrets)."""
    env = {**os.environ, "GH_TOKEN": os.environ["BOT_PAT"]} if bot and os.environ.get("BOT_PAT") else None
    res = subprocess.run(["gh", *args], capture_output=True, text=True, env=env)
    if check and res.returncode != 0:
        raise RuntimeError(f"gh {args[0]} {args[1] if len(args) > 1 else ''} failed: {res.stderr.strip()[:300]}")
    return res


def _repo() -> str:
    return os.environ.get("GITHUB_REPOSITORY", "")


def list_rendered() -> list[str]:
    local = os.environ.get("LOCAL_RENDERS")
    if local:
        return sorted(p.stem for p in Path(local).glob("*.mp4"))
    res = _gh("release", "view", RENDERS_TAG, "-R", _repo(), "--json", "assets",
              "-q", ".assets[].name", check=False)
    if res.returncode != 0:
        return []  # no renders yet
    return sorted(n[:-4] for n in res.stdout.split() if n.endswith(".mp4"))


def fetch_video(ep_id: str, dest: Path) -> Path:
    local = os.environ.get("LOCAL_RENDERS")
    if local:
        return Path(local) / f"{ep_id}.mp4"
    dest.mkdir(parents=True, exist_ok=True)
    _gh("release", "download", RENDERS_TAG, "-R", _repo(), "-p", f"{ep_id}.mp4", "-D", str(dest), "--clobber")
    return dest / f"{ep_id}.mp4"


def rendered_assets() -> dict:
    """{episode id: {"label": ..., "updatedAt": ...}} for every finished video on the renders release"""
    local = os.environ.get("LOCAL_RENDERS")
    if local:
        return {p.stem: {"label": "", "updatedAt": "9999-01-01T00:00:00Z"} for p in Path(local).glob("*.mp4")}
    res = _gh("release", "view", RENDERS_TAG, "-R", _repo(), "--json", "assets", check=False)
    if res.returncode != 0:
        return {}  # no renders yet
    return {a["name"][:-4]: {"label": a.get("label") or "", "updatedAt": a.get("updatedAt", "")}
            for a in json.loads(res.stdout).get("assets", []) if a["name"].endswith(".mp4")}


def asset_names() -> set[str]:
    """every file name on the renders release"""
    local = os.environ.get("LOCAL_RENDERS")
    if local:
        return {p.name for p in Path(local).glob("*")}
    res = _gh("release", "view", RENDERS_TAG, "-R", _repo(), "--json", "assets", "-q", ".assets[].name", check=False)
    return set(res.stdout.split()) if res.returncode == 0 else set()


def fetch_cover(ep_id: str, dest: Path) -> Path | None:
    """the episode's cover image from the renders release, or None if it has none"""
    name = f"{ep_id}-cover.jpg"
    local = os.environ.get("LOCAL_RENDERS")
    if local:
        return Path(local) / name if (Path(local) / name).exists() else None
    res = _gh("release", "download", RENDERS_TAG, "-R", _repo(), "-p", name, "-D", str(dest), "--clobber", check=False)
    return dest / name if res.returncode == 0 and (dest / name).exists() else None


def ensure_release(tag: str, repo: str, notes: str, bot: bool = False) -> None:
    if _gh("release", "view", tag, "-R", repo, check=False, bot=bot).returncode != 0:
        _gh("release", "create", tag, "-R", repo, "--title", tag, "--notes", notes, bot=bot)


def upload_render(files: list[Path], label: str = "") -> None:
    local = os.environ.get("LOCAL_RENDERS")
    if local:
        import shutil

        Path(local).mkdir(parents=True, exist_ok=True)
        for f in files:
            if Path(f).resolve() != (Path(local) / Path(f).name).resolve():
                shutil.copy(f, Path(local) / Path(f).name)
        return
    ensure_release(RENDERS_TAG, _repo(), RENDERS_NOTES)
    # the video's display label is the stamp of the episode it was made from (gh: "file#label")
    names = [f"{f}#{label}" if label and str(f).endswith(".mp4") else str(f) for f in files]
    _gh("release", "upload", RENDERS_TAG, "-R", _repo(), "--clobber", *names)


def publish_public(video: Path, media_repo: str) -> str:
    ensure_release(IG_TAG, media_repo, "Temporary public copies for Instagram. Removed after posting.", bot=True)
    _gh("release", "upload", IG_TAG, "-R", media_repo, "--clobber", str(video), bot=True)
    return f"https://github.com/{media_repo}/releases/download/{IG_TAG}/{video.name}"


def remove_public(name: str, media_repo: str) -> None:
    _gh("release", "delete-asset", IG_TAG, name, "-R", media_repo, "-y", check=False, bot=True)


def save_secret(name: str, value: str) -> bool:
    """Store a rotated token back into GitHub secrets (needs BOT_PAT). Never prints the value."""
    pat = os.environ.get("BOT_PAT")
    if not pat or not value:
        return False
    env = {**os.environ, "GH_TOKEN": pat}
    res = subprocess.run(["gh", "secret", "set", name, "-R", _repo()], input=value, text=True,
                         capture_output=True, env=env)
    return res.returncode == 0
