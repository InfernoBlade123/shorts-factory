# Show Bible

> PLACEHOLDER — the owner will supply the real plot, cast and visual references.
> Until then this describes the working default. Claude reads this before writing anything.

## The show in one line
Short, punchy stories acted out by a recurring cast of blocky, game-style 3D characters.
Every episode is a small real-life situation with a **twist ending** that makes people
comment, rewatch, and follow for "Part 2".

## Audience
Older teens and young adults (aim: ~19). Not made for kids. PG-13: drama, jokes,
light romance, money, school and first-job life. No graphic violence, sexual content,
slurs, drugs, or anything that targets real people.

## Cast (must match show/characters.json)
- **Maya** — sharp, honest, the one who notices things. Gets mad fast, forgives slower.
- **Dev** — impulsive, charming, always has a scheme. Usually wrong, occasionally genius.
- **Zane** — the rival. Smug, rich-kid energy, secretly insecure.

## Episode rules
1. **Hook first.** Line 1 must create a question in the first 2 seconds. `hook_text` is a
   2–6 word on-screen teaser (e.g. "He spent ALL of it?!").
2. **Length.** 6–12 lines, ~70–120 spoken words total (≈ 25–50 s). Never over 60 s.
3. **Twist.** The last 1–2 lines flip the situation. The `end_card` is a question or
   cliffhanger that invites comments ("Sell it or keep it?", "Part 2?").
4. **Talk like real people.** Short lines (max ~20 words). Contractions. No narration.
5. **Use the camera.** Mix shots: `closeup_speaker` for reactions and punchlines,
   `two_shot` for back-and-forth, `wide` for entrances and group moments.
   `walk_in` for a character's first entrance; `jump`, `facepalm`, `shrug`, `point`,
   `wave` sparingly — at most one action per line, most lines `none`.
6. **Emotion on every line** that has one: neutral, happy, angry, sad, shocked, smug.
7. **Sets:** classroom, bedroom, street, cafe.
8. **Music mood:** chill, funny, tense, sad, none.
9. **Continuity:** read `show/story-so-far.md`. Recurring jokes and arcs are good;
   contradictions are not. Multi-part arcs: max 3 parts.
10. **Never** use the word "Roblox", real brands, real people, or song lyrics.

## Titles, hashtags, descriptions
- `posts.youtube_title`: curiosity gap, max ~60 chars, one emoji max.
- `posts.description`: one question to the viewer that invites a comment.
- `hashtags`: 3–5, broad + niche (e.g. #story #animation #relatable #storytime).
