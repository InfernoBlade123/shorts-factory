# Shorts Factory — notes for Claude

Narrated 2-minute "world stories" with blocky 3D toy characters → YouTube Shorts, TikTok, Instagram Reels.
Owner's audience: older teens / young adults (~19). Uploads are NOT made for kids.

## Your job here
Mostly **writing episodes**: use the `/write-episodes` skill. Specialist subagents (`.claude/agents/`:
trend-scout, story-critic, packaging-expert, video-inspector, analytics-analyst) run only at the steps in
`AGENT_WORKFLOW.md` or when the owner asks; vidIQ calls that cost credits need the owner's budget first. Never commit episodes the owner
hasn't approved. Code changes: run `python -m pytest -q` and `cd engine && npx tsc --noEmit`.
If you change the director's vocabulary, run `python -m pipeline.schema_gen`.

## Map
- `show/` — bible.md (story rules, the 12 parts), cast.json (character library), show.json (voice,
  speed, length cap), used-ideas.md (premises already used)
- `schema/episode.schema.json` — the episode format (generated); `python -m pipeline.validate` checks files.
  Working example: `tests/fixtures/ep900-demo-spark.json`
- `pipeline/` — narrate.py (Kokoro, per sentence, word times) → align.py (optional whisper) →
  director.py (beats → engine story.json: cuts, cameras, actors, crowds, fx, sounds; dressing.py props)
  → make_episode.py (engine build-video.ts, mix_audio.py, Remotion render 720×1280, ffmpeg upscale
  1080×1920 + loudness; `--board` = storyboard sheet) → cover.py (cover still, no captions; text from posts.cover or show/covers.json) ;
  posttext.py (per-platform posting pack) ; produce.py (render all new → GitHub release)
- `engine/` — the 3D engine (Three.js in Remotion): src/engine (avatars, faces, clips, sets, looks, vfx,
  camera), src/remotion (Final, Captions), scripts/ (build-video, mix_audio, align, storyboard,
  script_check), sfx/ (sound library + usage.md)
- `pipeline/publish/` — youtube.py, tiktok.py, instagram.py, schedule.py, run.py, media_host.py
- `.github/workflows/` — produce.yml (render on push; "demo" input), publish.yml (post at slots), tests.yml
- `config/publish.json` — which platforms are on, timezone, slots; `state/posted.json` — what's posted
- `docs/connect-accounts.md` — connecting the apps for auto-posting; `docs/channel-setup.md` — making the accounts (name, bios, pictures in docs/brand/); `docs/posting/` — posting
  kits per batch (`python -m pipeline.posttext <episodes>`)
- `docs/formats.md` — length presets (show.json `length`/`lengths`) and other video formats (cinematic-film);
  `docs/audio.md` — the mix, voice options, sound files to add; `episodes/voice/<id>.m4a` — owner's own narration
- `.claude/skills/` — write-episodes (ours) + MIT packs: yt-script/hookscore.py, yt-package/title.py,
  yt-retention/retention.py, ig-human/detect.py+humanize.py, yt-seo, yt-viral, ig-caption, ig-reel,
  cinematic-film (second format). Run their scripts with `python3 -I`.

## Rules
- No credentials in the repo; GitHub secrets only. Never print token values. The repo is public.
- No "Roblox" name/logo/assets, no real brands, no copyrighted music, no wording copied from the
  reference scripts (engine/scripts/script_check.py).
- Max 175 s per episode (YouTube Shorts allow 3 min); aim for 120–140 s. 1080×1920 @ 30 fps.
