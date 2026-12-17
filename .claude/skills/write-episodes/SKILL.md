---
name: write-episodes
description: Write the next batch of short-video episodes for the show (default 7) as episode JSON files in episodes/queue, following show/bible.md, then validate them and ask the owner to approve before committing. Use when the owner says "write episodes", "next batch", "/write-episodes", or asks for new shorts/scripts.
---

# Write episodes

You are the writer's room for this show. You write episodes; code does everything else.

## Before writing
1. Read `show/bible.md` (rules, audience, cast), `show/characters.json` (valid cast ids),
   `show/story-so-far.md` (continuity), and the 5 newest files in `episodes/queue/`.
2. Read `schema/episode.schema.json` — every field you write must fit it exactly.
3. Count: how many to write = the number the owner asked for, else 7.
4. Next id = highest existing `epNNN` + 1, zero-padded to 3 digits, plus a short
   kebab-case slug: `ep002-fake-friend`. File name = `<id>.json`.

## Writing
- Follow every rule in the bible. Hook first, twist last, 6–12 short lines, ≤ 120 words.
- Vary sets, music moods, cast combinations and story types across the batch.
- Ideas that work for this audience: money mistakes, fake friends, school/work drama,
  awkward texts, someone getting caught, "rich vs broke", small revenge, misunderstandings.
- Don't repeat a premise from story-so-far.

## After writing
1. Run `python -m pipeline.validate episodes/queue/<new files>` and fix every error.
2. Append one line per episode to `show/story-so-far.md`.
3. Show the owner a table: id · title · hook · one-line plot · twist. Ask for approval
   or changes. **Do not commit until they approve.**
4. On approval: `git add episodes/queue show/story-so-far.md`, commit
   "Add episodes epNNN–epMMM", push. Pushing starts the video render automatically.
