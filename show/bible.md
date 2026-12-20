# Show Bible: narrated world stories

Claude reads this before writing anything. The owner can change any of it.

## The show in one line
Two-minute "world stories" told by one deadpan narrator over blocky 3D toy characters: a world with one
magic law, a kid who got the worst version of it, and a disaster only that kid can fix.

## Audience
Older teens and young adults (about 19). **Not made for kids.** PG-13 at most: peril, jokes, a little
heartbreak. No gore, sexual content, slurs, drugs, real people, real brands, or the name of any real game.

## Format (the auto-director handles the pictures; you write the words and the beats)
- **Length:** 370 to 435 words (about 2 minutes at 188 words a minute). Never over 470 words.
  TikTok only pays for videos over 1 minute, so never go under about 200.
- **Title:** Title Case, 3 to 6 words, 20 to 33 characters, **one emoji at the very end**.
  It states the world's law as a plain fact ("Every Kid Gets A Flame 🔥") or a warning
  ("Don't Wake The Lighthouse 🌊"). Never "I", never a question, never the twist.
- **Voice:** first person, a kid, dry and matter-of-fact. Impossible things said as plain facts.
- **Sentences:** short. Typical 5 to 7 words; a quarter of them 4 words or fewer; one or two long ones
  (up to about 20). Fragments at the peaks ("Mud. Miles of it."). One sound word per big impact ("Pop.").
- **Tense:** the world in present tense, the event in past tense from the turn on, the coda in present.
- **Numbers** are round and big ("three hundred years"); write them as they should be read.
- **Speech** is rare: a few short lines at most.

## The 12 parts (in order; the % is how far through the words each part starts)
| # | Part | Starts | What it does |
|---|---|---|---|
| 1 | Premise | 0 % | "In this world, …" — the law in one sentence, with a picture in it |
| 2 | How it works | 2–6 % | "You see, …" — two or three tiny, funny examples, in parallel sentences |
| 3 | The rule | 3–17 % | the one law or limit that matters later; short enough for a sign |
| 4 | The odd detail | 16–21 % | something slightly wrong nobody explains: the seed of the twist |
| 5 | The narrator | 12–27 % | a kid with the worst version; three specifics, one of which saves everyone later |
| 6 | The cost | 27–39 % | how others treat them: a nickname, a rival with the best version |
| 7 | The keepsake | 17–40 % | a parent's or grandparent's saying or object, stated once, not understood yet |
| 8 | The turn | 34–43 % | one short sentence starts the event ("Then came …") |
| 9 | Everyone fails | 45–62 % | the strong ones try, one after another, and fail for a stated reason |
| 10 | The reframe | 58–73 % | what the law really meant; the flaw is the tool; the keepsake line again |
| 11 | The act | 62–90 % | short physical beats; a first try falls short, then success; a silent crowd |
| 12 | Coda | last 4–8 % | "Now …" — the new normal, and a callback joke of 4 to 14 words |

Design the reframe first, then plant its clues in parts 4, 5 and 7. Every odd detail pays off.
Family is the emotional anchor. Nobody is punished: the rival is rescued and becomes a friend.
The last line makes people smile, not gasp.

## House phrases you may reuse
"In this world," · "You see," · "And there's only one rule." · "But here's the weird part." ·
"… always says one thing." · "Now everyone calls me …" · "Nobody called me … again."
Everything else is new wording. `python engine/scripts/script_check.py out/<id>/script.txt` flags any
run of five words copied from the reference scripts.

## Never reuse (taken by the reference videos)
Worlds: fire and water kingdoms with a volcano; a sea that pulls back once a century; an undersea kingdom
behind a line; a stone that hands out animal powers; ghost pets; zombies walking to a radio tower; powers
from birth stars; a headless horseman; a Roman battle; the Titanic. Names: Sens, Leo, Rex, Duke, Mia, Kai,
Zara, Bubbles, Tank, Finch. Powers or flaws: mud, shells, gills, snail, goldfish ghost, climbing, no star,
the pumpkin bucket. Also check `show/used-ideas.md` and never repeat one of our own premises.

## What the 3D world can show
Sets: `fireStreet` (red-roofed town street with fire bowls), `waterStreet` (pale blue-roofed street),
`tabletPlaza` (gravel square by a dark rock wall), `kitchen` (a home), `nightField` (open ground, houses on
the horizon), `fireCourtyard` / `waterCourtyard` (castle courtyards for ceremonies), `volcano` (a huge
mountain that can erupt), `aerialKingdoms` (a bird's-eye map, for an opening shot, no people).
Times: `day`, `dusk`, `night`, `rain`, `golden` (warm late light for the coda).
Effects: rain, embers, a rain `cloud` over someone's head, small white dry `clouds` over everyone in the shot, burning roofs (`flames`), steam, smoke,
a flame in a hand (`spark`, `handflame`, `handflames`), an erupting volcano. Events can make a cloud pop in,
pour or vanish, a hand flame light or go out, or a jet of fire shoot from a hand.
Crowds: calm, worried, panic, cheer, stunned. People: blocky characters with flat drawn faces
(18 expressions) and simple gestures. **Pick premises these can show.** No animals, vehicles, water
creatures or monsters exist yet; describe those in words and show people reacting.

## Characters
`show/cast.json` is a library of ready-made characters (kid, girl, bully, mom, dad, grandma, mayor,
teacher, baker, guard). Copy the ones you need into an episode's `cast` and recolour them; the main
character wears a colour nobody else wears. Options are in `engine/src/schema/cast.ts`.
