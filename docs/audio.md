# Audio: what the mix is made of, and how to make it better

An episode's sound has four layers, mixed by `engine/scripts/mix_audio.py`:

| Layer | Where it comes from now | Settings (`show/show.json`) |
|---|---|---|
| Voice | Kokoro (free, local): `am_fenrir`, `af_heart` or `af_bella` per episode, or **your own recording** | `voices`, `speed`, `voice_fx` |
| Music bed | a track from `assets/music/<mood>/`, else a synthesised pad (a stand-in) | `music_bed_db`, `pad_bed_db`, `duck_db` |
| Sound effects | `engine/sfx/` (your pack + public-domain world sounds); `hit`/`whoosh` are synthesised unless a file with that name exists | `engine/sfx/usage.md` |
| World layers | rain, fire, crowds, looped under a shot | added by the director |

What the mixer does (since this change):
- **Voice polish** (`voice_fx: "clean"`): rumble cut under 70 Hz, a little warmth (200 Hz) and presence
  (3.2 kHz), gentle 2.5:1 compression. `"off"` gives the raw voice.
- **Ducking**: the bed sits `music_bed_db` (real track) or `pad_bed_db` (the pad) under the voice while
  someone talks and rises by `duck_db` in real pauses. Gaps shorter than 0.4 s are held, so it never pumps.
- **Space for words**: a real music track gets a 4 dB dip at 2.4 kHz, where consonants live.
- **Rhythm**: sentences are 0.30 s apart; a punch (3 words or fewer, like "Pop."), a "!" or a "?" gets
  0.45 s, a "…" 0.6 s, so lines land and their sound effect has room.
- Loudness: −14 LUFS, true peak −1.5 dB (the platforms' targets), hard stop at the end of speech.

## Why the prototype's audio was weak
1. **The music was a synthesised pad**: sine-wave chords standing in for real music. It sounds like an
   organ hum. It is now 4 dB quieter, but the real fix is real tracks (below).
2. **The world sounds were missing**: `rain_heavy`, `fire`, `thunder` and the others had credits but no
   files, so the director skipped them silently. They are now in `engine/sfx/` (below).
3. **The voice**: Kokoro `am_puck` is one of its mid-rated voices, read with the same 0.3 s gap after
   every sentence. The owner picked `am_fenrir`, `af_heart` and `af_bella` from samples: they are now the
   pool in `show/show.json` `"voices"`; each episode names the one that fits its narrator.

## Options, best first

| Option | Cost | Quality | How |
|---|---|---|---|
| **Your own voice** | free | best for retention (a real person) | record the script on your phone, save as `episodes/voice/<episode id>.m4a` (or .wav/.mp3). The pipeline cleans it up (rumble cut, light noise reduction, leading silence trimmed) and times every word with whisper. The repo is public, so the recording will be too. |
| Another Kokoro voice | free | good; `af_heart` and `af_bella` are Kokoro's best-rated voices, `am_michael`/`am_fenrir` the strongest male US ones | set `"voice"` in `show/show.json` (all episodes) or in one episode |
| Kokoro a little faster | free | snappier | `"speed": 1.1` |
| vidIQ voiceover | about 28 credits per 1,000 characters: a 2-minute script ≈ 56–84 credits, so 1–2 episodes a month on the free 150 credits | very good, with emotion tags | the main session generates it with vidIQ after the owner approves the credits, saves it as `episodes/voice/<id>.mp3`, and the pipeline uses it like a recording |
| Other free local TTS | free | Piper: worse than Kokoro. Chatterbox (MIT): expressive, slow on CPU | not wired in; possible later |
| ElevenLabs free tier | free | excellent | **not usable**: its free plan forbids commercial use and monetised Shorts are commercial |

Music:
- Put royalty-free tracks in `assets/music/<mood>/` (`chill`, `tense`, `funny`, `sad`) and set an episode's
  `"music"` to that mood. One track per mood is enough; with several, each episode picks one.
- Free sources that allow monetised videos: the **YouTube Audio Library** (Studio → Audio Library; pick
  "no attribution required"), **Pixabay Music**, **FreePD** (CC0). Avoid anything "non-commercial", and
  any track with a Content ID claim note. TikTok's in-app sounds can't be used in uploaded files.
- What to pick: instrumental, no drums or soft drums, no vocals, a steady mood for 2–3 minutes,
  "lo-fi", "ambient", "cinematic underscore", "quirky pizzicato" (funny), "dark ambient" (tense).

Sound effects: drop a WAV named exactly as below into `engine/sfx/` and it is used from the next render
(a 16-bit or 24-bit WAV, any sample rate; trim silence at the start). Add a line to `engine/sfx/credits.json`
or tell Claude where it came from.

## The sound library now
All the slots below are filled with CC0 recordings (no credit needed, commercial use fine) or sounds made
in code; sources and original pages are in `engine/sfx/credits.json`, the guide is `engine/sfx/usage.md`.
- Loops cut seamlessly (1.5 s crossfade): `rain_heavy`, `rain_light`, `fire`, `amb_day` (forest birds),
  `amb_night` (frogs and crickets), from Freesound recordings collected as CC0 by the noixer project.
- One-shots from the Wyzowl SFX Kit (CC0, 320 sounds made from scratch): `thunder`, `drip`, `splash`,
  `hit` (a deep boom, replaces the synthesised thump), `whoosh`, `ding`, `pop`.
- Made in code (`engine/scripts/synth_sfx.py`): `hiss`, `heartbeat`.
- The kit has 300 more (risers, shimmers, applause, booms, clocks, notification sounds): copy any into
  `engine/sfx/` under a short name to use it.

Music (public domain, from FreePD; see `assets/music/README.md` for the list): two tracks per mood
in `assets/music/chill/`, `tense/`, `funny/`, `sad/`. An episode with no `"music"` uses `show.json`
`"music"` (`chill`). A track shorter than the episode repeats with a 2 s crossfade.

Still wanted (none found under a free licence on the sites this machine can reach):
- `gasp_crowd.wav`: a small crowd gasp, 1–2 s.
- `record_scratch.wav`: a record scratch / freeze, about 1 s.
