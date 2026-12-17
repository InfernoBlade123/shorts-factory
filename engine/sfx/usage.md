# Sound library: what each sound is for

Read this before placing sounds. The first table is the user's own pack with the user's own instructions; follow them.
The second table is the public-domain set fetched for the story world (rain, fire, crowds). Use both: the pack gives the
edit its punctuation (pops, whooshes, risers), the second gives the world its sound.

## The user's pack (their labels)
| Sound | Length | What it is | Where to use it |
|---|---|---|---|
| `whoosh_air` | 0.97 s | whoosh (the click at the end removed) | camera whips and fast moves |
| `bell_pop` | 0.86 s | pop in / pop out with a bell-like ring | something popping in or out of the picture |
| `loading_soft` | 1.03 s | soft loading sound | when something is loading, filling or getting ready |
| `pop_soft_in` | 0.17 s | soft pop-in | a gentle appearance; a good default pop |
| `camera_shutter` | 0.64 s | camera shutter | a snapshot, a freeze, a reveal held like a photo |
| `riser` | 1.84 s | riser | building up to a cut or a reveal |
| `riser_fear` | 7.15 s | fear riser (long) | dread building: the threat approaches, before the disaster |
| `whoosh_quick` | 0.23 s | soft quick whoosh | small fast moves: a gesture, a quick pan, an object passing |
| `clock_tick` | 2.98 s | ticking clock | time passing, waiting, a countdown |
| `pop_soft` | 0.12 s | soft pop | small appearances and face changes |
| `loading_anim` | 3.81 s | soft loading for animation | under something being built, drawn or assembled on screen |
| `money` | 0.83 s | money sound | money, prices, treasure, a reward |
| `pop_b` | 0.76 s | pop | appearances; alternate with the other pops |
| `click` | 0.19 s | click | a switch, a decision, a small precise action |
| `whoosh_short` | 0.15 s | whoosh | camera whips and fast cuts; alternate with whoosh_air |
| `riser_burst` | 2.31 s | soft riser that starts slow and then bursts | a build that ends in an impact or a big reveal |
| `pop_c` | 0.23 s | pop | appearances; alternate with the other pops |
| `transition` | 0.77 s | transition sound | transitions and cuts to a new place or time |

How to place them:
- **Pops and clicks** go on the frame something appears, changes or is pointed at. Vary them: do not use the same pop twice in a row.
- **Whooshes** go on camera whips and fast moves, starting on the first frame of the move.
- **Risers must END on the cut or the reveal.** Give the sound a `lead` equal to its length (in seconds) so it starts early and peaks on the frame you name.
- **`transition`** goes on a hard change of place or time, on the first frame of the new shot.
- **`clock_tick`, `loading_soft`, `loading_anim`** run under waiting, counting or building moments; keep them a few dB down (`gain` -4).
- Keep the rain, fire and crowd layers as they are; these sounds are added on top, never instead.

## The story-world set (CC0 recordings and code-made sounds; sources in `credits.json`)
| Sound | Length | Kind | What it is |
|---|---|---|---|
| `pop` | 0.06 s | single event | a short bright pop |
| `drip` | 1.4 s | single event | water dripping into a basin: plink, plink |
| `thunder` | 3.8 s | single event | a thunderclap with a rolling rumble |
| `splash` | 0.7 s | single event | something dropping into water |
| `hiss` | 1.8 s | single event | steam hiss (made in code) |
| `hit` | 1.3 s | single event | a deep, rounded boom; replaces the synthesised impact thump |
| `whoosh` | 0.5 s | single event | a balanced swish; replaces the synthesised whoosh |
| `ding` | 1.0 s | single event | two bells rising: a realisation, a right answer |
| `heartbeat` | 2.1 s | single event | two slow heartbeats (made in code), under the tensest line |
| `rain_heavy` | 25 s | background layer (give it `dur`) | heavy rain; added by the director when rain is on screen |
| `rain_light` | 35 s | background layer | light night rain; added under places with `"time": "rain"` |
| `fire` | 38 s | background layer | campfire crackle; added when flames are on screen |
| `amb_day` | 40 s | background layer | birds in a forest by day; added very low under day and golden shots |
| `amb_night` | 40 s | background layer | frogs and crickets; added very low under dusk and night shots |
| `crowd_panic` | 11.7 s | background layer | crowd screaming |
| `crowd_cheer` | 5.1 s | background layer | short crowd cheer |

Still missing (only name them once the file is here): `gasp_crowd`, `record_scratch`.
A missing file is skipped silently.
