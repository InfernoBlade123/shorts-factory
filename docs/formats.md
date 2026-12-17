# Formats and lengths

The factory is built so the show can change shape later without starting over. Two things can vary:
how long an episode is, and what kind of video it is.

## Lengths (ready now)

`show/show.json` → `"length"` is the default for every episode; one episode can set its own `"length"`.
`python -m pipeline.validate` checks the word count against the preset and prints which one it used.

| Preset | Running time | Words | Beats | Shape |
|---|---|---|---|---|
| `short` | 30–45 s | 95–140 | 8–14 | premise, one example, the turn, the twist, a one-line coda |
| `1min` | 62–75 s | 195–235 | 16–22 | all 12 parts, each about half as long (TikTok pays only over 1 minute) |
| `2min` (default) | 120–140 s | 370–435 | 30–40 | all 12 parts (`show/bible.md`) |
| `3min` | 150–175 s | 470–540 | 40–50 | all 12 parts plus a second complication (YouTube Shorts stop at 3 minutes) |

Tell Claude "write 3 one-minute episodes" and `/write-episodes` uses the `1min` preset.
Longer than 3 minutes is no longer a Short: that would be a horizontal YouTube video, which needs a
16:9 camera in the engine (not built yet).

## Formats

| Format | Status | Made with | Good for |
|---|---|---|---|
| **World story** (blocky 3D toy characters, narrated) | the show; fully automatic on GitHub | `/write-episodes` → `pipeline/` + `engine/` | the channel's main series |
| **Cinematic explainer / documentary** (one camera gliding over a board of photos, cards, maps, numbers) | installed and tested locally (a 24 s 1080×1920 test film rendered in under 2 min); each film is a hand-made project | `.claude/skills/cinematic-film` (MIT, from Moh4696/cinematic-skill), voiced by Kokoro through `pipeline/tts_cli.py` | "the real history behind…", lore explainers, "how it works", top-N facts |

### Making a cinematic film
Ask Claude: "make a cinematic explainer about X, vertical, 60 s". It follows the skill's own gates
(beat table → stills → 30 s draft → final). Things specific to this project:
- Voice: `tts_say.py --cmd "cd <repo> && .venv/bin/python -m pipeline.tts_cli {txt} {out} --voice am_puck"`.
- Vertical: render with `--size 1080x1920`. The skill's templates are laid out for 16:9, so a vertical
  film's `scene.py` needs its board laid out for a tall frame (bigger cards, stacked top to bottom).
- Images: Wikimedia Commons public-domain/CC files only (`fetch_commons.py` refuses non-free ones), or
  your own. `credits.md` goes in the video description.
- Projects live outside the episode queue (e.g. `films/<name>/`); these are not auto-rendered on GitHub
  and are posted by hand or through vidIQ.
- Its setup: `pip install -r .claude/skills/cinematic-film/requirements.txt`, plus `libegl1` on Linux;
  `scripts/check_setup.py` says what is missing.

### Adding another format later
A format is (1) a writing guide (a skill), (2) a renderer that turns the written file into an MP4, and
(3) the shared finish: `make_episode.py`'s upscale/loudness step, `posttext.py` for the posting text,
and `pipeline/publish/` for uploads. Ideas that fit the same machinery: a "rank the worlds" tier list,
a two-character dialogue skit (two Kokoro voices), a "would you rather" choice video.
