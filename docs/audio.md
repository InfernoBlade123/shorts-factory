# Audio: what the mix is made of, and how to make it better

An episode's sound has four layers, mixed by `engine/scripts/mix_audio.py`:

| Layer | Where it comes from now | Settings (`show/show.json`) |
|---|---|---|
| Voice | Kokoro (free, local), voice `am_puck`, or **your own recording** | `voice`, `speed`, `voice_fx` |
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
2. **The world sounds were missing**: `rain_heavy`, `fire`, `thunder` and the others listed in
   `engine/sfx/usage.md` have credits but no files, so the director skipped them silently.
3. **The voice**: Kokoro `am_puck` is one of its mid-rated voices, read with the same 0.3 s gap after
   every sentence. Samples of the alternatives: `out/voice-samples/` (made locally; not in git).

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

## Sounds to add (exact file names)

Already wired in, but the files are missing (the director skips them until they exist):

| File | What | Length | Used when |
|---|---|---|---|
| `rain_heavy.wav` | heavy rain, no thunder, no music | a 20–60 s loop | rain is on screen |
| `rain_light.wav` | light rain / drizzle | a 20–60 s loop | places with `"time": "rain"` |
| `fire.wav` | fire or campfire crackle | a 20–60 s loop | flames on screen |
| `thunder.wav` | one thunder clap with a rumble tail | 2–5 s | a writer's `"sound": "thunder"` |
| `splash.wav` | water splash | 1–2 s | `"sound": "splash"` |
| `drip.wav` | one water drop | under 0.5 s | `"sound": "drip"` |
| `hiss.wav` | steam hiss | 1–3 s | `"sound": "hiss"` |

New slots that would lift the sound most:

| File | What | Length | Used when |
|---|---|---|---|
| `amb_day.wav` | quiet outdoor day: soft birds, light wind, no people talking | a 30–60 s loop | every day and golden-hour shot, very low |
| `amb_night.wav` | night: crickets, soft wind | a 30–60 s loop | every dusk and night shot, very low |
| `hit.wav` | a deep cinematic impact / boom (replaces the synthesised thump) | 1–2 s | camera shakes and big impacts |
| `whoosh.wav` | a clean whoosh (replaces the synthesised one) | about 0.8 s | built-in whooshes |
| `ding.wav` | a soft "realisation" chime | about 1 s | `"sound": "ding"` |
| `gasp_crowd.wav` | a small crowd gasp | 1–2 s | `"sound": "gasp_crowd"` |
| `record_scratch.wav` | record scratch / freeze | about 1 s | `"sound": "record_scratch"` at the reframe |
| `heartbeat.wav` | two slow heartbeats | about 1.5 s | `"sound": "heartbeat"` under the tensest line |

Music, one or two tracks per folder: `assets/music/chill/`, `tense/`, `funny/`, `sad/`
(2–3 minutes, instrumental, no vocals, licence that allows monetised videos).
