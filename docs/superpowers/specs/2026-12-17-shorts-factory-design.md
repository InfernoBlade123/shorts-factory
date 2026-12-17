# Shorts Factory — Design

**Date:** 2026-12-17 · **Status:** approved by owner ("make the whole workflow first work")

## Intent
An automated, zero-subscription pipeline that turns a recurring cast of original
blocky, game-style 3D characters into vertical story shorts (talking, with a plot)
and posts them to YouTube Shorts, TikTok and Instagram Reels. Claude Pro is the
only paid thing; everything else is free software or free platform APIs.

## Audience
Teens and young adults (aim ~19). Every upload is declared **not made for kids**.
Stories are PG-13 clean, written for older teens/young adults.

## Goals
- Claude writes episodes in weekly batches from a show bible; owner approves.
- Every other step (voices, animation, captions, music, mixing, posting) runs without
  Claude, on free GitHub Actions, with the owner's computer off.
- Consistent characters episode to episode.
- Stage 1: rendered videos + ready-to-paste captions land on a GitHub Release page for
  free native schedulers (YouTube Studio, TikTok, Meta Business Suite).
- Stage 2: automatic posting via YouTube Data API, TikTok Content Posting API
  (draft or direct mode), Instagram API — each switched on independently.

## Non-goals
- AI video generators (Higgsfield, OpenArt, Kling): paid credits, inconsistent faces.
- Using Roblox assets, logos or the Roblox name. The look is original "blocky style".
- Analytics dashboards, long-form video, thumbnails (Shorts don't use custom ones).

## Anti-goals (failure even if it "works")
- Anything that requires a paid subscription to keep running.
- Posting without the owner having approved the script.
- Copyrighted music or Roblox IP in videos.
- Silent failures: a failed post must fail the workflow run (GitHub emails the owner).

## Constraints
- Claude Pro usage budget: Claude is used only for writing episodes.
- GitHub Actions free tier: 2,000 min/month on a private repo.
- YouTube & TikTok API uploads are private-only until the owner's app passes each
  platform's free audit; Instagram works for the owner's own account in dev mode.
- Instagram needs the video at a public URL (unless Facebook Login for Business
  resumable upload is used).

## Approaches (animation)
- **A. Code-built 3D (Remotion + Three.js) — chosen.** Fully automatic in the cloud,
  consistent, cheap to change; simpler low-poly look.
- B. Blender scripted — prettier, but slow renders exceed free cloud minutes.
- C. Roblox Studio + screen recording — most authentic, but manual every episode.

## Design
1. `show/` — bible (cast, tone, rules), `characters.json` (look + voice per character),
   `story-so-far.md` (running continuity).
2. `episodes/queue/*.json` — one file per episode (schema in `schema/episode.schema.json`).
3. `pipeline/` (Python): validate → TTS per line (Kokoro, local, free) → timeline
   (frames, word timings, mouth envelope) → audio mix (voices + music ducked under
   speech, loudness-normalised) → Remotion silent render → ffmpeg mux → `out/<id>.mp4`.
4. `renderer/` (Remotion + react-three-fiber): blocky characters (box head/torso/arms/
   legs, box-built face with emotion eyebrows and audio-driven mouth), 4 sets
   (classroom, bedroom, street, cafe), camera shots (wide, two_shot,
   closeup_speaker), actions (wave, point, shrug, facepalm, jump, walk_in), word-by-word
   captions, hook text, end card.
5. `.github/workflows/produce.yml` — on push to `episodes/queue`, render new
   episodes and upload `<id>.mp4` + `<id>.txt` (posting pack) to the `renders` release.
6. `.github/workflows/publish.yml` — hourly; if a posting slot is due, post the next
   unposted rendered episode to each enabled platform, record in `state/posted.json`.
7. `.claude/skills/write-episodes/` — the weekly Claude command.

## Left to the builder
Exact geometry, colours, camera numbers, caption styling — owner will supply
references later and the look will be restyled then.
