# Agent workflow

The main Claude session is the executive producer. It writes the episodes (with `/write-episodes`),
decides, and edits files. Five specialist subagents in `.claude/agents/` give it independent checks and
research. The production pipeline itself (narration, director, 3D engine, render, upload) is code and is
not touched by agents.

**Agents run only when a step below calls for them, or when the owner asks.** Nothing runs on a timer.
Each agent starts with no memory of the conversation, so every call costs its own reading; that is why
the team is small and why each call gets only the files it needs.

## The team

| Agent | Role | When | Model | Edits files? |
|---|---|---|---|---|
| `trend-scout` | niche strategy + live trends + opportunity scoring | monthly, or when asked for new directions | sonnet | writes `docs/research/` only |
| `story-critic` | story editor + retention critic | every drafted batch, before the owner sees it | sonnet | no |
| `packaging-expert` | titles, descriptions, hashtags, cover frame, per-platform notes | every batch after story-critic | sonnet | no (returns a JSON snippet) |
| `video-inspector` | render/export engineer + visual QA | after a `--board` or a render, when a video is to be checked | sonnet | no |
| `analytics-analyst` | performance review → lessons | monthly once ≥ 5 videos are public, or when asked | sonnet | appends `docs/performance-log.md` |

Roles the original 15-agent plan listed, and where they live instead:
- Idea developer, story architect, scriptwriter → the main session with `/write-episodes` (one writer
  keeps the voice and continuity; splitting a 400-word script across three agents costs three times as much).
- Video director, animation director, storyboard → `pipeline/director.py` (turns beats into shots,
  cameras, faces, effects, sounds, deterministically and for free); `--board` renders the storyboard.
- Audio producer → `engine/scripts/mix_audio.py` + the director's sound cues; the voice is set in
  `show/show.json`.
- Export engineer + final quality inspector → `video-inspector` (technical + visual) and `story-critic`
  (story); the episode tests and `make_episode.py` checks (frame count, size, loudness).
- Platform strategist + SEO expert → `packaging-expert`.
- Niche strategist + trend scout + opportunity analyst → `trend-scout`.

## Free tools the team uses (no credits)
Local scripts from the MIT skill packs in `.claude/skills/`, run with `python3 -I`:
- `yt-script/hookscore.py`: hook score for an episode's first line (main session and `story-critic`).
- `ig-human/detect.py`: AI-text fingerprint and sentence rhythm of a script (main session, `story-critic`).
- `yt-package/title.py`: title lint and ranking before any paid title score (`packaging-expert`).
- `yt-retention/retention.py`: drop-off points from a YouTube Studio retention CSV the owner exports, a
  free alternative to vidIQ's retention call (`analytics-analyst`).
- `yt-viral`, `yt-seo`, `ig-caption`, `ig-reel`: methods (SKILL.md) for trend digging, descriptions,
  Instagram captions; used as references, not as separate steps.

## Phases

### A. Research (monthly, ~25 vidIQ credits)
1. Owner: "run trend research, budget 25 credits".
2. Main → `trend-scout` with the budget. It reads the bible, used ideas and the last report, researches,
   writes `docs/research/<date>-trends.md`, returns the top 3 opportunities.
3. Main reviews the evidence, picks the direction, tells the owner in a few lines.
Skip when the last report is under a month old and nothing changed.

### B-C. Write a batch (every batch)
1. Main runs `/write-episodes` (pitches → owner picks → scripts + beats → `python -m pipeline.validate`).
2. Main → `story-critic` with the new file paths. **In parallel** → `packaging-expert` with the same paths
   (they read different things and don't depend on each other).
3. Main applies the fixes it agrees with (it may overrule a critic, and says why), applies the packaging
   snippet, re-validates. If story-critic said FAIL, replace that episode; if REVISE with structural
   problems, one more story-critic pass on that episode only. Never more than 2 review rounds.
4. Optional: `python -m pipeline.make_episode <ep> --board` → `video-inspector` on the board
   (catches hidden faces, empty frames, cut-off labels before a long render).
5. Main shows the owner the table from `/write-episodes` plus the critics' verdicts.
   **Owner approval gate: nothing is committed before the owner says yes.**

### D-E. Production (code, no agents)
Commit + push → GitHub "Produce videos" renders each new episode → Releases → renders.

### F-G. Inspection (when the owner wants a check before posting)
1. Download or locate the mp4 (`out/<id>.mp4`, or the run's artifact).
2. Main → `video-inspector`. FAIL or REVISE → main fixes the episode (or reports an engine bug to the
   owner) → re-render → inspect again. Only a PASS is presented as ready.

### H. Publishing (owner's explicit yes only)
- Automatic: the Publish workflow posts on schedule once platform API access is approved (`README.md`).
- Manual: download from Releases, paste from `<id>.txt`.
- Through vidIQ (free for YouTube, TikTok, Instagram once those accounts are connected in vidIQ): the
  main session drafts the post with the vidIQ tools, shows it, and publishes only after the owner says
  "post it". Report per platform whether it was accepted, scheduled or failed; never call a draft "posted".

### I. Analytics (monthly, ~15 vidIQ credits)
Main → `analytics-analyst` with the budget → log + recommendations → main passes the relevant lines to
the next `trend-scout` run and `/write-episodes` batch. One bad video never changes the show's rules.

## Rules every call follows
- Evidence: no invented numbers, trends or search volumes; URLs and dates for anything external.
- Originality: no copied stories, titles, thumbnails, characters, brands, logos or real-game assets.
- Audience: older teens and young adults; content judged honestly, uploads are not "made for kids".
- vidIQ credits: the owner approves a budget before any call that spends credits (5 per research or
  analytics call, free plan 150 a month). Free calls: balance, profile, connected channels and accounts.
- Handoffs are the agent's "Agent Report" block only; detail stays in files.
- Disagreement is expected: critics must reject weak work; the main session decides and says why.

## Invoking
- One agent: "use the story-critic agent on episodes/queue/ep004-*.json", or `@story-critic ...`.
- A batch, full flow: "write the next batch with the agent workflow". The main session follows B-C.
- Research: "run trend research with 25 credits".
- Check a video: "inspect ep004 with video-inspector".
- Monthly review: "run the analytics review with 15 credits".
- Agents can't call each other; only the main session delegates.

## Cost guide (Claude Pro usage, rough)
- A batch of 3 written in the main session: the baseline.
- + story-critic and packaging-expert: roughly +40-60 % on top of the baseline.
- + video-inspector on a board: small (a few images and commands).
- trend-scout / analytics-analyst: about one batch's worth each, once a month.
- The full 15-agent pipeline per episode would have been several times the baseline for little extra
  quality, since most of those roles are done by code already.
