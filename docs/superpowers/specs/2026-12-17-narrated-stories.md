# Addendum: narrated 2-minute world stories (replaces the dialogue format)

Decided with the owner on 2026-12-17: the show switches from 20–40 s dialogue skits to 2-minute narrated
"world stories" in the style of the owner's blocky-3d-story-video skill. Narrator: Kokoro AI voice.
Sounds: the owner's pack (owner confirmed the rights) plus CC0 crowd recordings. Repo made public so
GitHub Actions minutes are unlimited.

## What changed
- `renderer/` (react-three-fiber dialogue renderer) is replaced by `engine/`, the skill's Three.js engine
  (characters, 18 faces, gestures, 9 sets, 8 looks, effects, crowds, one-word Poppins captions).
- Episodes are a story split into ~30–40 beats (`schema/episode.schema.json`). `pipeline/director.py`
  turns beats into ~1 shot per 1.4 s: a cut on every sentence and every `/`, long sentences split near a
  clause break, framing sequences per beat (wide → medium → close …), alternating camera sides with a
  creep-in, whips and whooshes on place changes, actors laid out per set, crowds by mood, effects, hand
  flames, word-timed events (faces, gestures, shakes, pops, clouds, flames), set dressing, and
  "faces alive" (no expression held over ~1 s).
- Picture 720×1280 (9:16) rendered by the engine, upscaled to 1080×1920 with ffmpeg (lanczos), capped at
  3.5 Mb/s so a 2-minute file stays under TikTok's 64 MB single-upload limit.
- Narration: Kokoro reads one sentence at a time (exact sentence starts; pauses at commas matched to
  the audio; proportional inside phrases). On GitHub, faster-whisper refines word times; the estimate
  is the fallback.
- Audio: the engine's mix_audio.py (voice, drumless pad 7 dB under, sound effects, hard stop at the last
  word), then two-pass loudness to −14 LUFS.
- Length cap 175 s (YouTube Shorts up to 3 min; TikTok Creator Rewards needs over 1 min).
