# Connect YouTube, TikTok and Instagram so videos post themselves

You do the sign-ins (only you can). Claude never sees your passwords or tokens: they go straight into
GitHub **Secrets**, which stay private even though the repo is public. After that, GitHub posts on its own,
two videos a day, with the title, description, tags, captions, pinned comment text and cover image.

**What you need:** the three accounts from `docs/channel-setup.md`, and a computer (Windows or Mac) with
Python installed for two short sign-in scripts (YouTube and TikTok). Instagram needs no script.

Where secrets go: github.com/InfernoBlade123/shorts-factory → **Settings** → **Secrets and variables** →
**Actions** → **New repository secret**. Type the name exactly as written here and paste the value.

---

## 0. Get the project on your computer (once)
1. Install Python from python.org (tick "Add Python to PATH" on Windows).
2. On the repo page: green **Code** button → **Download ZIP** → unzip it.
3. Open a terminal in that folder (Windows: right-click the folder → "Open in Terminal") and run:
   ```
   pip install requests
   ```

## 1. YouTube (about 15 minutes)
1. Go to console.cloud.google.com, signed in with the **channel's** Google account.
   Top bar → project picker → **New project** → name it `shorts-poster` → Create.
2. Menu → **APIs & Services** → **Library** → search "YouTube Data API v3" → **Enable**.
3. **APIs & Services** → **OAuth consent screen** (may be called "Google Auth Platform"):
   User type **External** → app name `shorts-poster` → your email in the two email boxes → Save.
   Under **Audience / Test users**, add the channel's Gmail. Then press **Publish app** so it says
   "In production" (otherwise the sign-in expires after 7 days). You can ignore the "unverified app" warning;
   it only affects you.
4. **Credentials** → **Create credentials** → **OAuth client ID** → Application type **Desktop app** → Create →
   **Download JSON**. Put the file in the project folder and rename it `client_secret.json`.
5. In the terminal: `python scripts/youtube_auth.py client_secret.json`
   A browser opens. Sign in with the channel's account → "Advanced" → "Go to shorts-poster" → Allow.
   The terminal prints three lines. Make three secrets from them:
   `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`. Then delete `client_secret.json`.
6. **Thumbnails**: verify the channel at youtube.com/verify (a text code to your phone). Without this,
   YouTube refuses custom thumbnails (the video still posts).
7. **Important, Google's rule:** uploads from a new, unaudited API project are locked to **private**.
   Fill in the free audit form on day 1: support.google.com/youtube/contact/yt_api_form
   (say: "uploads my own original animated Shorts to my own channel, about 2 a day").
   It can take a few weeks. Until it passes, each YouTube upload lands as private and you flip it to
   public in YouTube Studio (one tap). Claude can't skip this; it's Google's rule for every new app.

## 2. TikTok (about 20 minutes, then a wait for TikTok's review)
1. Go to developers.tiktok.com → log in with the channel's TikTok → **Manage apps** → **Connect an app**.
2. Fill in: app name `shorts-poster`, category Entertainment, a short description ("posts my own animated
   videos to my own account"), an icon (use `docs/brand/profile.jpg`), and the Terms/Privacy links.
   For both links you can use the repo's address: https://github.com/InfernoBlade123/shorts-factory
3. **Add products**: **Login Kit** and **Content Posting API**. In Content Posting API turn on
   **Direct Post**. Scopes: `user.info.basic`, `video.upload`, `video.publish`.
4. **Redirect URI** (under Login Kit → Web): `https://github.com/InfernoBlade123/shorts-factory`
   (the page only needs to exist; you copy the address it lands on).
5. Copy the **Client key** and **Client secret** from the app page, then in the terminal:
   `python scripts/tiktok_auth.py CLIENT_KEY CLIENT_SECRET https://github.com/InfernoBlade123/shorts-factory`
   Open the link it prints, approve, then paste the **whole address** the browser lands on back into
   the terminal. It prints the secrets to make: `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_REFRESH_TOKEN`.
6. **Submit the app for review** (button on the app page). Takes days to two weeks.
7. **TikTok's rule:** until the app passes TikTok's Direct Post audit, videos can only go up **private**.
   So we start in **draft mode**: each video arrives in your TikTok inbox (a notification), you open it,
   paste the caption from the posting kit, pick the cover and tap Post (about 20 seconds each). After the
   audit passes, Claude switches it to direct posting with caption and cover set automatically.

## 3. Instagram (about 15 minutes, no review needed for your own account)
1. In the Instagram app: the account must be **Professional → Creator** (`docs/channel-setup.md` step 5).
2. Go to developers.facebook.com → log in (a Facebook account is needed to make developer apps) →
   **My Apps** → **Create app** → use case "Manage messaging & content on Instagram" (or "Other" → type
   **Business**) → name `shorts-poster`.
3. In the app: **Instagram** → **API setup with Instagram login** → **Add account** → log in with the
   channel's Instagram → then **Generate token** next to it. Copy the long token.
4. Secret: `IG_ACCESS_TOKEN` = that token. (It lasts 60 days and the robot renews it every time it posts.)
5. Instagram fetches the video from a public link, so also add a repository **variable** (Secrets and
   variables → Actions → **Variables** tab → New repository variable):
   `MEDIA_REPO` = `InfernoBlade123/shorts-factory`.

## 4. One GitHub token (lets the robot renew the TikTok and Instagram tokens)
github.com → your picture → **Settings** → **Developer settings** → **Personal access tokens** →
**Fine-grained tokens** → **Generate new token**: name `shorts-bot`, expiry 1 year, repository access
**Only select repositories → shorts-factory**, permissions **Contents: Read and write** and
**Secrets: Read and write**. Generate, copy, and save it as secret `BOT_PAT`.

## 5. Tell Claude "secrets are in"
Claude then does a **dry run** (contacts nobody, checks everything is wired), and then posts **one** video
for you to check, with YouTube set to unlisted and TikTok to your inbox. When you're happy, say "post them
all" and Claude switches on the schedule. From then on it posts by itself.

---

## What gets posted, and when
- **When:** 12:00 and 19:00 New York time, every day (lunch break and evening, when teens and young adults
  in the US scroll most; 19:00 New York is 16:00 on the US west coast). Change in `config/publish.json`.
- **Order:** oldest episode first; each platform gets the next one it hasn't had. 74 videos at 2 a day lasts
  about 5 weeks, and new episodes join the end of the line.
- **YouTube:** title, description with hashtags, tags, "not made for kids", category Entertainment,
  custom thumbnail (after phone verification).
- **TikTok:** caption with hashtags; cover frame (direct mode). In draft mode you paste the caption.
- **Instagram Reels:** caption with hashtags, cover image, also shared to the grid.
- **Pinned comments:** none of the three apps lets a robot pin a comment. The pinned-comment text is in each
  video's posting text (`<id>.txt` on the renders release); post and pin it from the app if you want it.
- Every post is recorded in `state/posted.json`, so nothing posts twice. If a platform fails, GitHub emails
  you and the others still post.

## Stopping it
Edit `config/publish.json` and set `"enabled": false` for a platform (or tell Claude "stop posting").
