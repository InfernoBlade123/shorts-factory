# Shorts Factory Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Episode JSON in → finished vertical video out → posted to YouTube/TikTok/Instagram on a schedule.

**Architecture:** Python package `pipeline/` does data, audio and publishing; Remotion
project `renderer/` turns a timeline JSON into silent video; GitHub Actions run both.

**Tech Stack:** Python 3.11+ (numpy, soundfile, kokoro-onnx, jsonschema, requests, pytest),
Node 22, Remotion 4.0.550, @remotion/three, @react-three/fiber 9, three, ffmpeg.

**Spec:** `docs/superpowers/specs/2026-12-17-shorts-factory-design.md`

## Global Constraints
- Video: 1080×1920, 30 fps, H.264 + AAC, loudness target −14 LUFS (linear two-pass; lands −14…−16 when peaks limit gain).
- Max episode length 60 s (fits all three platforms' short formats).
- Every YouTube upload: `selfDeclaredMadeForKids=false`. Every post text ends with the
  episode's hashtags; YouTube description contains `#shorts`.
- No credentials in the repo — only GitHub Actions secrets / env vars.
- Every platform client supports `dry_run=True` (no network) for tests.

## Review Focus
- Line text with punctuation/emoji/numbers → TTS must not crash; words still split for captions.
- Episode referencing a character missing from `characters.json` → clear validation error naming it.
- Publisher run when nothing is rendered yet → exits 0, posts nothing.
- Same slot seen by two hourly runs → only one post (state checked before posting).
- A platform API error → run fails non-zero, other platforms' results still recorded.

---

### Task 1: Episode schema + validation
**Files:** `schema/episode.schema.json`, `show/characters.json`, `pipeline/episode.py`, `tests/test_episode.py`
**Produces:** `load_episode(path) -> dict`, `load_characters(path) -> dict`,
`validate_episode(ep, characters) -> list[str]` (errors; empty = ok), CLI `python -m pipeline.validate <files…>`.
- [ ] Tests: valid sample passes; unknown speaker → error contains speaker id; line count 0 → error; unknown set → error; emoji text passes.
- [ ] Implement; run `pytest tests/test_episode.py`; commit.

### Task 2: Voices (TTS)
**Files:** `pipeline/voice.py`, `tests/test_voice.py`
**Produces:** `synthesize_line(text, voice, speed) -> (np.ndarray float32 mono, sr=24000)`,
`clean_for_tts(text) -> str` (strips emoji, keeps punctuation).
- [ ] Tests: `clean_for_tts("lol 😂 ok")=="lol ok"`; synth returns >0.2 s audio (skipped if model files absent).
- [ ] Implement with kokoro-onnx; model paths from env `KOKORO_MODEL`, `KOKORO_VOICES`, default `.models/`.

### Task 3: Timeline + mix
**Files:** `pipeline/timeline.py`, `pipeline/mix.py`, `pipeline/music.py`, `tests/test_timeline.py`, `tests/test_mix.py`
**Produces:** `build_timeline(ep, characters, clips: list[np.ndarray], sr) -> dict` (props for Remotion,
keys: fps,width,height,durationInFrames,set,cast,lines,mouth,hookText,endCard);
`mix_audio(clips, starts_s, total_s, music: np.ndarray|None, sr) -> np.ndarray`;
`default_music(seconds, sr, mood) -> np.ndarray` (procedural, license-free).
Rules: lead-in 0.3 s, gap 0.25 s, tail 1.5 s; words get frames proportional to char length;
mouth envelope = per-frame RMS normalised 0..1 per speaker; music 0.25 gain, 0.08 under speech.
- [ ] Tests: frame math for 2 lines; words cover the line's frames exactly; mouth array length == durationInFrames; mix length == total; music quieter under speech.

### Task 4: Renderer (Remotion)
**Files:** `renderer/src/{index.ts,Root.tsx,Episode.tsx,types.ts,Captions.tsx,Overlays.tsx}`,
`renderer/src/scene/{Character.tsx,Sets.tsx,CameraRig.tsx,poses.ts}`
**Consumes:** timeline props from Task 3. Composition id `Episode`, dimensions/duration from props via `calculateMetadata`.
- [ ] `npx tsc --noEmit` clean; render sample props to `out/test.mp4`; extract frames and look at them.

### Task 5: make_episode CLI
**Files:** `pipeline/make_episode.py`, `pipeline/validate.py`
**Produces:** `python -m pipeline.make_episode episodes/queue/<id>.json` → `out/<id>.mp4` + `out/<id>.txt`.
- [ ] End-to-end on sample episode; ffprobe shows 1080×1920, 30fps, audio, duration ≈ timeline.

### Task 6: Publishing clients + scheduler
**Files:** `pipeline/publish/{youtube.py,tiktok.py,instagram.py,schedule.py,run.py,media_host.py}`, `config/publish.json`, `tests/test_schedule.py`, `tests/test_publish_clients.py`
**Produces:** `due_slot(now_utc, cfg, state) -> str|None`; `post_youtube(video, meta, creds, dry_run)`,
`post_tiktok(...)`, `post_instagram(...)` each `-> dict` (platform id); `run.main()`.
- [ ] Tests: slot due within 3 h window only once; next-episode pick skips posted; clients build correct requests (mocked `requests`).

### Task 7: GitHub Actions + Claude skill + docs
**Files:** `.github/workflows/{produce.yml,publish.yml}`, `.claude/skills/write-episodes/SKILL.md`,
`CLAUDE.md`, `README.md`, `scripts/{youtube_auth.py,tiktok_auth.py,instagram_token.md}`
- [ ] YAML parses; skill frontmatter valid; README setup steps complete for each platform.
