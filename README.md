# Shorts Factory

Automatic 2-minute narrated story videos for **YouTube Shorts, TikTok and Instagram Reels**:
blocky 3D toy characters in a small 3D town, one AI narrator, one-word captions, sound effects and a
music bed. Claude Pro writes the stories. Everything else is free and runs on GitHub, with your computer off.

```
 you + Claude            GitHub (free, automatic)
 ─────────────           ───────────────────────────────────────────────────────────────
 /write-episodes  ──►  episodes/queue/*.json ──► Produce videos ──► "renders" release page
 (story + beats,                                  (narration, ~100 shots,   │  <id>.mp4 + <id>.txt
  you approve)                                     3D render, sound)        ▼
                                                                  Publish (a few times a day)
                                                                  ├─► YouTube Shorts
                                                                  ├─► TikTok (draft or direct)
                                                                  └─► Instagram Reels
```

## Your weekly routine (≈10–15 min)
1. Open Claude Code in this repo and type **`/write-episodes`** (or "write 5 episodes").
   Claude pitches titles, you pick, Claude writes each story and its beat list.
2. Read the table Claude shows you. Ask for changes, then say "approved".
3. Claude commits and pushes. GitHub renders the videos (see "Render time" below).
4. **Stage 1** (until the platforms approve your apps): open the repo's **Releases → renders**
   page and download each `.mp4`, plus its `.txt` (titles and captions to paste). Schedule
   them for free in YouTube Studio, TikTok's scheduler and Meta Business Suite.
   **Stage 2:** nothing. The Publish workflow posts automatically.

## What it costs
| Thing | Cost | Limit that matters |
|---|---|---|
| Claude Pro | your subscription | writing only; a weekly batch is a small part of your usage |
| GitHub + Actions | free | **unlimited on a public repo**; a private repo's 2,000 min/month is only a few 2-minute videos |
| Voices (Kokoro), Remotion, ffmpeg | free | Remotion is free for individuals and teams of ≤3 |
| YouTube / TikTok / Instagram APIs | free | approvals described below |

---

## One-time setup

### 1. Put this project on GitHub
1. The repository must be **public** so GitHub Actions minutes are free and unlimited (a 2-minute 3D
   video takes a long time to render on GitHub's free machines). Nothing secret is stored in it:
   passwords and tokens live in GitHub **Secrets**, which stay private on a public repo.
   Note: anyone can then see the stories and download finished videos from the Releases page.
2. Repo **Settings → Actions → General → Workflow permissions → "Read and write permissions"** → Save.
3. Test: **Actions → Produce videos → Run workflow**, tick **demo**, Run. When it finishes, the demo video
   is a download at the bottom of that run's page. Real episodes appear under **Releases → renders**.
   This is Stage 1, and it already works.

Step-by-step, with every click: **`docs/connect-accounts.md`**. The short version:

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
4. Instagram downloads the video from a **public link**. Since this repo is public, set repo variable
   `MEDIA_REPO` = `yourname/shorts-factory` (this repo) (**Settings → Secrets and variables → Actions →
   Variables**). Each video is placed on its "ig-media" release for a minute and deleted after posting.
5. Create a fine-grained token (GitHub **Settings → Developer settings → Fine-grained tokens**) with
   access to both repos: **Contents: read & write** and **Secrets: read & write**. Save it as secret
   `BOT_PAT`. It also lets the robot save refreshed TikTok and Instagram tokens.

### 5. Switch platforms on
Edit `config/publish.json`: set `"enabled": true` per platform, and your `timezone` and `slots`.
If you change the slot times, also change the cron hours in `.github/workflows/publish.yml`.
Test with **Actions → Publish → Run workflow** and tick "Dry run", then once with "Post now".

---

## Changing the look
- How stories are written: `show/bible.md` and `.claude/skills/write-episodes/SKILL.md`.
- Episode length: `show/show.json` `"length"` (`short` 30–45 s, `1min`, `2min`, `3min`), or per episode.
  Other kinds of video (the cinematic explainer format): `docs/formats.md`.
- Narrator voice and speed: `show/show.json` (`voice`, `speed`), or per episode (`"voice"`).
  The show uses three (`"voices"`): am_fenrir (boy narrators), af_heart and af_bella (girl narrators);
  others: am_puck, am_michael, am_onyx, bm_george, bf_emma, and more. **Your own voice:** save a recording as `episodes/voice/<episode id>.m4a`.
- Audio options, mix settings and the list of sound files worth adding: `docs/audio.md`.
- Characters: `show/cast.json` is a library; each episode carries its own `cast`.
- How beats become shots (camera, cuts, crowds, sounds): `pipeline/director.py`.
- The 3D engine (characters, faces, sets, lighting, effects, captions): `engine/src/`.
- Sound effects: `engine/sfx/` (see `engine/sfx/usage.md`). Rain, fire, thunder, splash, pop, drip, hiss and
  day/night ambience (`amb_day`, `amb_night`) are used automatically when their files are there
  (e.g. `engine/sfx/rain_heavy.wav`); a `hit.wav` or `whoosh.wav` replaces the synthesised one.
- Music: two public-domain tracks per mood in `assets/music/<mood>/` (`chill`, `funny`, `tense`, `sad`);
  an episode sets `"music": "<mood>"` (default `chill` from `show.json`, `"pad"` for the old generated
  pad, `"none"` for no music). Add more tracks to a folder and episodes spread across them.

## Preview before the long render
`python -m pipeline.make_episode episodes/queue/<id>.json --board` renders one still per shot as a
contact sheet, `out/<id>/board.jpg`, in a few minutes. Claude uses it to check staging.

## Specialist agents
Five Claude subagents check and research around the pipeline (they never replace it): `trend-scout`
(monthly trend research, can use vidIQ), `story-critic` and `packaging-expert` (every batch, before you
approve), `video-inspector` (checks a storyboard or video), `analytics-analyst` (monthly review). They run
only when a step calls for them or you ask, e.g. "inspect ep004 with video-inspector". The full flow, costs
and approval gates are in `AGENT_WORKFLOW.md`.

Skill packs in `.claude/skills/` (MIT, each folder keeps its LICENSE): `yt-script` (hook scorer),
`yt-package` (title linter), `yt-seo`, `yt-viral`, `yt-retention` (reads a YouTube Studio retention CSV,
free), `ig-human` (finds AI-sounding text), `ig-caption`, `ig-reel` from Jake Schincariol's
youtube-agent-skill and instagram-agent-skill; `cinematic-film` from Moh4696/cinematic-skill
(a second video format, `docs/formats.md`). The local scripts are free and run without network.

## Render time
GitHub's free machines have no graphics card, so every frame is drawn in software. The episode maker splits
the video into one frame range per CPU core, renders each range in its own browser, and joins the pieces.
Measured: the 97-second demo took **36 minutes on 4 cores** (about 1.4 frames per second). Public repos get
4-core machines; a private repo gets 2, which takes about twice as long and uses up its 2,000 free
minutes a month quickly. Each episode renders on its own machine, up to 10 at once, and a run may last
almost 6 hours.

Quality knobs (environment variables; the defaults are set in `pipeline/make_episode.py`):
| Variable | Default | What it does |
|---|---|---|
| `REMOTION_AO_SCALE` | 0.5 | size of the soft contact-shadow (ambient occlusion) pass; 1 = full size, about 2× slower, looks the same |
| `REMOTION_AO_SAMPLES` | 16 | shadow-pass samples; 0 turns it off (flatter, about 2× faster) |
| `REMOTION_BLUR_SAMPLES` | 8 | copies drawn for motion blur on fast camera moves (about 2% of frames) |
| `REMOTION_MSAA` | 4 | edge smoothing |
| `RENDER_PARTS` | CPU cores | how many browsers render at once |

## Run it on your own computer (optional)
Needs Python 3.11+, Node 22, ffmpeg.
```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
mkdir -p .models && cd .models && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx && curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin && cd ..
cd engine && npm ci && npx remotion browser ensure && cd ..
python -m pipeline.make_episode tests/fixtures/ep900-demo-spark.json     # → out/ep900-demo-spark.mp4
```
Optional, for exact word timing: `pip install faster-whisper` and set `ALIGN=whisper`.

## Credits
- 3D engine, captions and sound pack: from the "blocky-3d-story-video" skill supplied by the owner.
  The 18 sounds marked as the owner's pack in `engine/sfx/usage.md` are the owner's own.
- `crowd_cheer.wav`, `crowd_panic.wav`: CC0 recordings from freesound.org (see `engine/sfx/credits.json`).
- Rain, fire and day/night ambience: CC0 Freesound recordings (ali-k, cagancelik, sonidosreales245,
  greysound) as collected by github.com/abetusk/noixer. Thunder, drip, splash, hit, whoosh, ding, pop:
  Wyzowl SFX Kit (CC0, github.com/wyzowl/sfx-kit). Hiss and heartbeat: made in code.
- Music in `assets/music/`: public domain (CC0) tracks from FreePD by Alexander Nakarada, Kevin MacLeod,
  Bryan Teoh and Rafael Krux (list in `assets/music/README.md`).
- Poppins Bold font: SIL Open Font License (`engine/public/fonts/OFL-Poppins.txt`).
- Narration: Kokoro TTS (Apache 2.0).
- Skill packs in `.claude/skills/yt-*`, `ig-*`: MIT, © 2026 Jake Schincariol; `cinematic-film`: MIT,
  © 2026 exploraX. Licence texts are in each folder.

## When something breaks
GitHub emails you when a workflow fails. Open **Actions**, click the red run, and read the last lines.
- `missing secret …`: add that secret.
- `YouTube error 403 … quota`: the daily API quota is used up; it resets at midnight Pacific.
- `Instagram processing failed`: usually a video Instagram couldn't fetch. Check `MEDIA_REPO` is public.
- `… runs N s, over the 175 s limit`: shorten that story (YouTube Shorts allow up to 3 minutes).
- `beat N: …`: an episode file names a place, person or word that doesn't exist; fix the file.
- Platform tokens expired: re-run the matching `scripts/*_auth.py` and update the secret.
