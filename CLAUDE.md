# Shorts Factory — notes for Claude

Animated story shorts (blocky 3D characters) → YouTube Shorts, TikTok, Instagram Reels.
Owner's audience: older teens / young adults (~19). Uploads are NOT made for kids.

## Your job here
Mostly **writing episodes**: use the `/write-episodes` skill. Never commit episodes the owner
hasn't approved. Code changes: run `python -m pytest -q` and `cd renderer && npx tsc --noEmit`.

## Map
- `show/` — bible.md (story rules), characters.json (look + Kokoro voice), story-so-far.md
- `schema/episode.schema.json` — the episode format; `python -m pipeline.validate` checks files
- `pipeline/` — voice.py (Kokoro TTS) → timeline.py (frames, word timings, mouth) → mix.py/music.py
  → make_episode.py (calls Remotion, ffmpeg) ; produce.py (render all new → GitHub release)
- `pipeline/publish/` — youtube.py, tiktok.py, instagram.py, schedule.py, run.py, media_host.py
- `renderer/` — Remotion + react-three-fiber. scene/Character.tsx, Sets.tsx, CameraRig.tsx, poses.ts;
  Captions.tsx, Overlays.tsx. Preview: `npx remotion studio --props=../out/<id>/props.json`
- `.github/workflows/` — produce.yml (render on push), publish.yml (post at slots), tests.yml
- `config/publish.json` — which platforms are on, timezone, slots; `state/posted.json` — what's posted

## Rules
- No credentials in the repo; GitHub secrets only. Never print token values.
- No "Roblox" name/logo/assets, no real brands, no copyrighted music.
- Max 60 s per episode; 1080×1920 @ 30 fps.
