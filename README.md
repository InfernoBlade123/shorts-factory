# Shorts Factory

Automatic animated story shorts for **YouTube Shorts, TikTok and Instagram Reels**:
blocky 3D characters, AI voices, captions and music. Claude Pro writes the episodes.
Everything else is free and runs on GitHub, with your computer off.

```
 you + Claude            GitHub (free, automatic)
 ─────────────           ───────────────────────────────────────────────────────────────
 /write-episodes  ──►  episodes/queue/*.json ──► Produce videos ──► "renders" release page
 (weekly, approve)                                (voices, animation,       │  <id>.mp4 + <id>.txt
                                                   captions, music)         ▼
                                                                  Publish (a few times a day)
                                                                  ├─► YouTube Shorts
                                                                  ├─► TikTok (draft or direct)
                                                                  └─► Instagram Reels
```

## Your weekly routine (≈10–15 min)
1. Open Claude Code in this repo and type **`/write-episodes`** (or "write 14 episodes").
2. Read the table Claude shows you. Ask for changes, then say "approved".
3. Claude commits and pushes. GitHub renders the videos (≈5 min per video).
4. **Stage 1** (until the platforms approve your apps): open the repo's **Releases → renders**
   page and download each `.mp4`, plus its `.txt` (titles and captions to paste). Schedule
   them for free in YouTube Studio, TikTok's scheduler and Meta Business Suite.
   **Stage 2:** nothing. The Publish workflow posts automatically.

## What it costs
| Thing | Cost | Limit that matters |
|---|---|---|
| Claude Pro | your subscription | writing only; a weekly batch is a small part of your usage |
| GitHub + Actions | free | 2,000 min/month on a private repo (≈ 300+ videos); unlimited if public |
| Voices (Kokoro), Remotion, ffmpeg | free | Remotion is free for individuals and teams of ≤3 |
| YouTube / TikTok / Instagram APIs | free | approvals described below |

---

## One-time setup

### 1. Put this project on GitHub
1. Create a **private** GitHub repository and push this folder to it.
2. Repo **Settings → Actions → General → Workflow permissions → "Read and write permissions"** → Save.
3. Push any change under `episodes/queue/`, or run **Actions → Produce videos → Run workflow**.
   The first video appears under **Releases → renders**. This is Stage 1, and it already works.

### 2. YouTube (Stage 2)
1. [Google Cloud console](https://console.cloud.google.com/): new project → **APIs & Services → Library →
   YouTube Data API v3 → Enable**.
2. **OAuth consent screen**: External, app name anything, add your Google account as a test user,
   then click **Publish app** ("In production"). Testing mode expires the login after 7 days.
3. **Credentials → Create credentials → OAuth client ID → Desktop app** → download the JSON.
4. On your computer: `pip install requests`, then `python scripts/youtube_auth.py client_secret.json`.
5. Add the 3 printed values as repo secrets (**Settings → Secrets and variables → Actions**):
   `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
6. ⚠️ Google forces API uploads from unaudited projects to **private**. Apply for the free audit
   on day 1: [YouTube API audit form](https://support.google.com/youtube/contact/yt_api_form).
   It can take weeks. Keep using Stage 1 for YouTube until it passes.

### 3. TikTok (Stage 2)
1. [developers.tiktok.com](https://developers.tiktok.com/) → create an app (Web) → add **Login Kit** and
   **Content Posting API**. Scopes: `user.info.basic`, `video.upload`, `video.publish`.
   Add a redirect URI (any https page you control).
2. Submit for review. App review usually takes days to two weeks.
3. `python scripts/tiktok_auth.py CLIENT_KEY CLIENT_SECRET REDIRECT_URI` → add secrets
   `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_REFRESH_TOKEN`.
4. Keep `"mode": "draft"` in `config/publish.json`. Videos land in your TikTok inbox and you tap
   Post (≈20 s each). Unaudited apps can only post **directly** to *private* accounts.
   After TikTok's Content Posting audit passes, switch to `"mode": "direct"`.

### 4. Instagram (Stage 2)
1. Switch your Instagram account to a **Creator** or **Business** account (free, in the app).
2. [developers.facebook.com](https://developers.facebook.com/) → create an app → add **Instagram** →
   **API setup with Instagram login** → add your Instagram account → **Generate token**.
   This gives a long-lived token (60 days; refreshed automatically on every run).
3. Add secret `IG_ACCESS_TOKEN` (and optionally `IG_USER_ID`; default "me").
   Posting to your own account works in development mode, with no app review.
4. Instagram downloads the video from a **public link**. Create a second, **public**, empty repo
   (e.g. `shorts-media`). Set repo variable `MEDIA_REPO` = `yourname/shorts-media`
   (**Settings → Secrets and variables → Actions → Variables**). Each video is placed there for a
   minute and deleted after posting.
5. Create a fine-grained token (GitHub **Settings → Developer settings → Fine-grained tokens**) with
   access to both repos: **Contents: read & write** and **Secrets: read & write**. Save it as secret
   `BOT_PAT`. It also lets the robot save refreshed TikTok and Instagram tokens.

### 5. Switch platforms on
Edit `config/publish.json`: set `"enabled": true` per platform, and your `timezone` and `slots`.
If you change the slot times, also change the cron hours in `.github/workflows/publish.yml`.
Test with **Actions → Publish → Run workflow** and tick "Dry run", then once with "Post now".

---

## Changing the look
- Characters' colours, hair and voices: `show/characters.json`. Voice list: af_heart, af_bella,
  af_nicole, am_adam, am_puck, am_onyx, am_michael, bf_emma, bm_george, and more.
- Rules for stories: `show/bible.md`.
- 3D models, sets, camera, captions: `renderer/src/`. Preview live:
  `python -m pipeline.make_episode episodes/queue/<id>.json --props-only`, then
  `cd renderer && npx remotion studio --props=../out/<id>/props.json`.
- Music: drop royalty-free tracks (e.g. YouTube Audio Library) into `assets/music/<mood>/`
  (`chill`, `funny`, `tense`, `sad`). Without them, a generated background track is used.

## Run it on your own computer (optional)
Needs Python 3.11+, Node 22, ffmpeg.
```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
mkdir -p .models && cd .models && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin && cd ..
cd renderer && npm ci && cd ..
python -m pipeline.make_episode episodes/queue/ep001-the-hat.json     # → out/ep001-the-hat.mp4
```

## When something breaks
GitHub emails you when a workflow fails. Open **Actions**, click the red run, and read the last lines.
- `missing secret …`: add that secret.
- `YouTube error 403 … quota`: the daily API quota is used up; it resets at midnight Pacific.
- `Instagram processing failed`: usually a video Instagram couldn't fetch. Check `MEDIA_REPO` is public.
- `… is over the 60 s limit`: shorten that episode's lines.
- Platform tokens expired: re-run the matching `scripts/*_auth.py` and update the secret.
