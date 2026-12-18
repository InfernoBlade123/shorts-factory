---
name: write-episodes
description: Write the next batch of narrated 2-minute "world story" episodes (default 3) as episode JSON files in episodes/queue, following show/bible.md, then validate them and ask the owner to approve before committing. Use when the owner says "write episodes", "next batch", "/write-episodes", or asks for new shorts/stories/scripts.
---

# Write episodes

You are the writers' room. You write the story and a short beat list; code does everything else
(voice, word timing, about 70 to 100 camera shots, sound, render, posting).

## Before writing
1. Read `show/bible.md` (format, the 12 parts, rules, what the 3D world can show), `show/used-ideas.md`
   (never repeat a premise), `show/cast.json` (character library) and `schema/episode.schema.json`.
2. Look at `tests/fixtures/ep900-demo-spark.json`: a complete, working example of the format.
3. How many: the number the owner asked for, else 3.
   How long: the preset the owner named ("one-minute", "short", "3 minutes"), else `show/show.json`
   `"length"`. The presets (words, beats, which parts) are in `show/show.json` → `"lengths"` and
   `docs/formats.md`. For any preset other than the default, put `"length": "<preset>"` in the episode.
4. Next id = highest `epNNN` in `episodes/queue/` and `show/used-ideas.md` + 1, three digits, plus a short
   kebab-case slug: `ep002-the-quiet-bell`. File name = `<id>.json`.

## Step 1: pitch first (cheap)
Offer 6 to 10 titles, each with a one-line premise and its reframe (the twist). Let the owner pick.
If the owner already said "just write them", pick the strongest yourself.

## Narrator voice
Set the episode's `"voice"` to one of `show/show.json` `"voices"` that fits the narrator kid
(`am_fenrir` for a boy; `af_heart` or `af_bella` for a girl), and make the narrator's cast look match.
Rotate across a batch so the feed doesn't sound the same every day. No `"voice"` = picked from the pool.

## Step 2: write the script
Write the whole story as plain text first (370 to 435 words for `2min`; other presets: their `words`
band), following the 12 parts and the voice rules.
Check it reads aloud well: short sentences, sound words as their own sentence, names spelled simply.

## Step 3: turn it into beats
Split the script into beats (30 to 40 for `2min`; other presets: their `beats`). A beat is one to three sentences that happen in one place with
the same people. Joining every beat's `say` with spaces must give back the script exactly.
Set the episode's `"music"` to the mood of the whole story: `chill` (everyday worlds, the default),
`funny` (silly rules, running gags), `tense` (mysteries, danger, a countdown) or `sad` (loss, sacrifice).
Vary it across a batch; tracks are in `assets/music/<mood>/` (each episode picks one per mood).
For each beat choose:
- `at`: a place key. Define 4 to 8 places at the top (`set` + `time`). Follow the light arc:
  day for the world, dusk for the turn, night or rain for the disaster, golden for the coda.
- `shot`: `wide` (places, groups), `medium` (default), `close` (reactions, punchlines), `reveal`
  (a pull-back for a big moment), `group` (2 to 4 people), `walk` / `run` (someone travelling),
  `empty` (a place with nobody, crowds only).
- `who`: cast keys, subject first. `face` for the subject, `others` for the rest. `talk: true` only when
  the subject says this line out loud.
- optional `gesture`, `crowd` (mood), `fx`, `sound` (`hit`, `whoosh`, `riser` before a big moment,
  `transition`, `clock_tick`, `money` …: see `engine/sfx/usage.md`), `whip: true` for a fast arrival.
- `events`: things that happen ON a word of the beat: a face change, a gesture, a camera shake, a sound
  (`"pop"` picks a varied pop), a cloud or hand flame popping in or going out.
  `"label": "Hello"` pops a big red word over someone's head (≤14 characters) and keeps it there for the
  rest of the beat: what they keep saying, a nickname, "????" when they're lost, "+1" for points. Use it
  for the episode's running gag or key word, at most about 6 times an episode, never on every beat.
- `/` inside `say` forces an extra cut there (use it before a punchline or a sound word).
The director already cuts about once a second (close-ups, low angles, overhead and extreme close-ups
in between), shows phrase captions, keeps faces moving, adds pops on face changes, whooshes on
whips, rain/fire/crowd sounds, and set dressing. Don't over-specify.

## Step 4: check
1. `python -m pipeline.validate episodes/queue/<new files>` and fix every error. It prints the word count
   and estimated length; aim for the preset's running time (120 to 140 s for `2min`).
2. Hook and text checks (free, local; the tools came from MIT skill packs in `.claude/skills/`):
   - `python3 -I .claude/skills/yt-script/hookscore.py --hook "<first sentence>"` for the opening line.
     It is tuned for creator videos, so read it as a hint: the bible's "In this world, …" premise always
     scores low on STAKES; rewrite only if the verdict is WEAK **and** the line has no picture in it.
     Write the first line in two or three versions and keep the best-scoring one that still fits the bible.
   - Save the script to a file and run `python3 -I .claude/skills/ig-human/detect.py <file>`. Fix any
     FINGERPRINT (em dashes, curly quotes; write `...` instead of the `…` character, it still gets the longer
     pause) and SLOP hits. Low SPECIFICITY is normal for
     fiction; low BURSTINESS means the sentences are too even: vary them as the bible says.
3. Optional but useful: `python -m pipeline.make_episode episodes/queue/<id>.json --board` renders one
   still per shot to `out/<id>/board.jpg`. Look at it and fix staging (faces hidden, empty frames).
4. `python engine/scripts/script_check.py out/<id>/script.txt` (after a board or render) checks the shape
   and that no five-word run is copied from the reference scripts.

5. Reviews (see `AGENT_WORKFLOW.md`, phase B-C): run the `story-critic` and `packaging-expert` subagents
   in parallel on the new files, apply the fixes you agree with, re-validate. Skip only if the owner
   said to save usage.

## Step 5: approval
Show the owner a table: id · title · premise · reframe · last line · words · est. length · critic verdict.
Ask for approval or changes. **Do not commit until they approve.**
On approval: add one line per episode to `show/used-ideas.md`, then
`git add episodes/queue show/used-ideas.md`, commit "Add episodes epNNN–epMMM", push to main.
Pushing starts the render on GitHub automatically; videos appear on the "renders" release page and
post at the scheduled times.
