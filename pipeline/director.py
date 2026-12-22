"""The auto-director: turns an episode's short beat list into the engine's story.json (about one shot per 1.4 s).

An episode is written as beats: a piece of the narration plus where it happens, who is in it and how they look.
This module decides the cuts, the camera for every shot, the actor positions, crowds, effects and sounds, so the
writer (Claude, on a Pro plan) only writes about 35 short beats for a 2-minute story instead of 100 JSON shots.

Picture size is 9:16. The engine's framings were measured on 3:4; with the same vertical field of view the
heights stay right and only the sides get narrower, so group shots move the camera back to keep everyone in.
"""
import copy
import math
import os
import re

from .dressing import SET_PARAMS, props_for
from .narrate import norm, tokens

FPS = 30
W, H = 720, 1280
HALF_W = math.tan(math.radians(47 / 2)) * W / H  # horizontal half-width per stud of distance

# ------------------------------------------------------------------ vocabulary
FACES = ["neutralTalk", "bigHappy", "laugh", "happyArcs", "dotSmile", "smug", "angryTalk", "angryFrown",
         "grittedAngry", "hollowShock", "scream", "worried", "nervous", "disgust", "deadpan", "blank",
         "eyesClosedTalk", "mouthSmall"]
GESTURES = ["rest", "shrugOut", "handUpQuick", "pointUp", "armsUp", "wave", "reachForward", "presentPlate",
            "castForward", "castUpBoth", "cheerLoop"]
SHOTS = ["wide", "medium", "close", "reveal", "group", "walk", "run", "empty"]
SETS = ["fireStreet", "waterStreet", "tabletPlaza", "kitchen", "nightField", "fireCourtyard", "waterCourtyard",
        "volcano", "aerialKingdoms"]
TIMES = ["day", "dusk", "night", "rain", "golden"]
AMBIENCE = {"day": "amb_day", "golden": "amb_day", "dusk": "amb_night", "night": "amb_night", "rain": "rain_light"}
MOODS = ["none", "calm", "worried", "panic", "cheer", "stunned"]
FX = ["rain", "embers", "cloud", "clouds", "flames", "steam", "smoke", "erupt", "spark", "handflame", "handflames"]
HAND_FX = {"spark": 0.5, "handflame": 0.9, "handflames": 0.75}
HAND = (-1.5, 1.8, 3.2)  # right palm, arm held forward and down (reachForward): local x, z and height
EVENT_FX = ["cloud", "pour", "vanish", "jet", "flame", "flameout"]
LABEL_Y = 6.5  # height of a floating word's centre: just above a standing character's head
SHAKES = ["impact", "rumble", "tremble"]
BUILTIN_SOUNDS = ["hit", "whoosh"]

PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous",
        "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs", "dotSmile": "happyArcs",
        "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank",
        "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan", "eyesClosedTalk": "neutralTalk"}
SCARED = {"hollowShock", "scream", "worried", "nervous", "blank"}
SHOCK = {"hollowShock", "scream", "grittedAngry"}
POPS = ["pop_soft", "pop_c", "pop_b", "pop_soft_in"]
WHOOSHES = ["whoosh_air", "whoosh_short"]

# ------------------------------------------------------------------ looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06,
            "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY_LIGHTS = {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95},
              "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}
STREET_DAY = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026}, "lights": DAY_LIGHTS}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06,
                "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0},
                   "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
GOLDEN_POST = {"toneMapping": "none", "exposure": 0.8, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95},
               "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0],
                                                                  "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
GOLDEN_SKY = {**BLUE_SKY, "top": "#6f8fd0", "horizon": "#f4c8a0", "haze": "#f6dcc0", "cloudLight": "#fff0dc", "cloudDark": "#c8a8a0",
              "sun": [0.08, 0.255, -1], "sunSize": 3, "sunColor": "#ffd59a", "sunGlow": 1.0}  # low sun ahead of the usual camera
GOLDEN = {"sky": GOLDEN_SKY, "lights": {"hemi": {"sky": "#e8cdb8", "ground": "#8a6a58", "intensity": 0.75},
                     "key": {"color": "#ffe2c0", "intensity": 2.3, "from": [0.5, 0.42, 0.7], "shadow": True}}, "post": GOLDEN_POST}
GOLDEN_IN = {"lights": {"hemi": {"sky": "#e6cfb8", "ground": "#8a6a54", "intensity": 1.45},
                        "key": {"color": "#ffe2c4", "intensity": 1.7, "from": [0.5, 0.6, 0.7], "shadow": True}}, "post": GOLDEN_POST}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.36, "radius": 0.8, "threshold": 0.92},
              "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0],
                                                               "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
NIGHT = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#9a6a60", "ground": "#3a2018", "intensity": 1.5},
                                        "key": {"color": "#ffe8dc", "intensity": 2.8, "from": [0.35, 0.6, 0.8], "shadow": True}}}
INDOOR = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55},
                     "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
PLAZA_DAY = {"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0},
                                         "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}


def look_for(set_id: str, time: str) -> tuple[str, dict | None, dict]:
    """(look id, look overrides, set params implied by the time of day)"""
    street = set_id in ("fireStreet", "waterStreet")
    lit = {"day": 0.0, "golden": 0.2, "dusk": 0.5, "night": 0.75, "rain": 0.3}[time]
    params = {"houses": {"lit": lit}} if street else {}
    if set_id == "kitchen":
        if time == "night":
            return "NIGHT_EMBER", NIGHT, params
        return "INTERIOR_NEUTRAL", GOLDEN_IN if time in ("golden", "dusk") else INDOOR, params
    if set_id == "nightField":
        if time in ("night", "dusk"):
            return "NIGHT_EMBER", NIGHT, params
        if time == "rain":  # a storm over the field, not a sunny sky with rain falling through it
            return "RAIN_OVERCAST", None, params
        return ("DAY_SUN", GOLDEN, params) if time == "golden" else ("DAY_SUN", STREET_DAY, params)
    if time == "night":
        if street:
            params["flames"] = True
        return "NIGHT_EMBER", NIGHT, params
    if time == "dusk":
        return "DUSK_MAGENTA", DUSK, params
    if time == "rain":
        if street:
            params["flames"] = False
        return "RAIN_OVERCAST", None, params
    if time == "golden":
        return "DAY_SUN", GOLDEN, params
    if set_id == "tabletPlaza":
        return "DAY_COOL", PLAZA_DAY, params
    if set_id == "fireCourtyard":
        return "FIRE_WARM", None, params
    if set_id == "waterCourtyard":
        return "PEACH_HIGHKEY", None, params
    return "DAY_SUN", STREET_DAY, params


# where people stand in each set (x, z), how far a wide shot may pull back, and the shadow box
STAGE = {
    "fireStreet": dict(anchor=(1.5, -6), wide=34, shadow={"focus": [0, 0, -8], "extent": 44}, outdoor=True),
    "waterStreet": dict(anchor=(1.5, -6), wide=34, shadow={"focus": [0, 0, -8], "extent": 44}, outdoor=True),
    "tabletPlaza": dict(anchor=(0, 0), wide=30, shadow={"focus": [0, 0, -4], "extent": 30}, outdoor=True),
    "kitchen": dict(anchor=(-2, -5), wide=15, shadow={"focus": [-4, 3, -3], "extent": 26}, outdoor=False,
                    params={"chairs": [], "table": None}),
    "nightField": dict(anchor=(0, 0), wide=32, shadow={"focus": [0, 0, -6], "extent": 44}, outdoor=True),
    "fireCourtyard": dict(anchor=(0, -2), wide=32, shadow={"focus": [0, 0, -8], "extent": 50}, outdoor=True),
    "waterCourtyard": dict(anchor=(0, -2), wide=32, shadow={"focus": [0, 0, -8], "extent": 50}, outdoor=True),
    "volcano": dict(anchor=(0, 0), wide=30, shadow={"focus": [0, 0, -200], "extent": 260}, outdoor=True),
    "aerialKingdoms": dict(anchor=(0, 0), wide=0, shadow={"focus": [0, 0, -600], "extent": 700}, outdoor=True),
}


class EpisodeError(ValueError):
    pass


# ------------------------------------------------------------------ helpers
def _lerp(a, b, u):
    return [a[i] + (b[i] - a[i]) * u for i in range(len(a))]


def cam(target, frm, push=0.2, drift=0.0, whip=None, out=None, shake=None, fov=47, rise=0.0, to=None):
    """creep-in camera (the default move), with an optional whip-in, whip-out and shake"""
    t, p0 = list(target), list(frm)
    near = math.dist(p0, t) < 9.5  # a close-up barely pushes, or the head leaves the frame
    p1 = list(to) if to else _lerp(p0, t, min(push, 0.06) if near else push)
    p1[1] += rise
    p1[0] += drift
    keys = []
    if whip:
        keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]},
                 {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else:
        keys.append({"u": 0, "pos": p0, "target": t})
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t, "ease": "linear"},
                 {"u": 1.07, "pos": p1, "target": [t[0] + out, t[1], t[2]], "ease": "easeInQuart"}]
    else:
        keys.append({"u": 1, "pos": p1, "target": t, "ease": "linear"})
    c = {"fov": fov, "keys": keys}
    if shake:
        c["shake"] = shake
    return c


def impact(f=0):
    return [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]


def rumble(f=0, n=50):
    return [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]


def tremble(f=0):
    return [{"f0": f, "f1": f + 25, "ampDeg": [0.25, 0.35], "mode": "random"}]


SHAKE_FN = {"impact": impact, "rumble": rumble, "tremble": tremble}


def layout(n: int, anchor) -> list[tuple[float, float, float]]:
    """(x, z, yaw) for n people standing together, turned a little toward the middle"""
    ax, az = anchor
    rows = {1: [(0, 0, 8)], 2: [(-1.7, 0, 18), (1.7, 0, -18)], 3: [(-2.7, 0.4, 22), (0, -0.6, 0), (2.7, 0.4, -22)],
            4: [(-3.9, 0.6, 24), (-1.3, -0.4, 8), (1.3, -0.4, -8), (3.9, 0.6, -24)]}
    return [(ax + x, az + z, yaw) for x, z, yaw in rows[min(n, 4)]] + \
        [(ax + (i - 4) * 2.4 - 1.2, az - 3.5, 0) for i in range(4, n)]


def crowd(area, n, pal, facing=0, cheer=0.0, seed=1, **kw):
    return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}


def crowds_for(set_id: str, anchor, mood: str, seed: int, lane: bool = False) -> list[dict]:
    if mood == "none":
        return []
    ax, az = anchor
    cheer = 0.8 if mood == "cheer" else 0.0
    m = "calm" if mood == "cheer" else mood
    walk = {"calm": 0.4, "worried": 0.5, "panic": 0.7, "stunned": 0.0, "cheer": 0.0}[mood]
    move = dict(mood=m, walk=walk, walkDir=0, bothWays=True, run=mood == "panic")
    pal1, pal2 = ("water", "fire") if set_id.startswith("water") else ("fire", "water")
    if set_id in ("fireStreet", "waterStreet"):
        if lane:
            return [crowd([-8, -80, ax - 2.5, -4], 22, pal1, 60, cheer, seed, **move),
                    crowd([ax + 5, -80, 13, -4], 22, pal2, -60, cheer, seed + 4, **move)]
        z0, z1 = az - 64, az - 8
        return [crowd([-8, z0, 12, z1], 34, pal1, 0, cheer, seed, **move),
                crowd([-8, z0, 12, z1], 26, pal2, 0, cheer, seed + 7, **move),
                crowd([-8, z0 - 70, 14, z0 - 4], 26, pal1, 0, cheer, seed + 3, **move),
                crowd([7, z1 + 1, 13, z1 + 9], 5, pal2, -40, cheer, seed + 5, mood=m)]
    if set_id == "kitchen" or set_id == "aerialKingdoms":
        return []
    if set_id in ("fireCourtyard", "waterCourtyard"):
        return [crowd([-18, -20, -4, az - 3], 40, pal1, 30, cheer, seed, mood=m),
                crowd([4, -20, 18, az - 3], 40, pal2, -30, cheer, seed + 3, mood=m)]
    if set_id == "volcano":
        return [crowd([-30, -60, 30, az - 10], 50, pal1, 180, cheer, seed, mood=m)]
    # plaza, field
    return [crowd([-16, az - 22, 16, az - 7], 46, pal1, 0, cheer, seed, **move),
            crowd([-16, az - 22, 16, az - 7], 30, pal2, 0, cheer, seed + 1, **move)]


# ------------------------------------------------------------------ cuts
def plan_cuts(beats_words: list[tuple[int, int]], forced: set[int], words: list[dict], pace: float = 1.0) -> list[int]:
    """word indices where shots start: every beat, every '/', every sentence, and long sentences split into pieces of
    about `pace` seconds (the 2026-12 reference cuts every 0.65 s at the median; 1.0 keeps more of each framing)"""
    t = lambda i: words[i]["t"]
    cuts = set(forced)
    for b0, b1 in beats_words:
        cuts.add(b0)
        for i in range(b0 + 1, b1):
            if re.search(r"[.!?\u2026][\"\u201d']?$", words[i - 1]["w"]):
                cuts.add(i)
    cuts = sorted(cuts)
    # split long shots at the clause break (or word) nearest the middle
    out = []
    ends = cuts[1:] + [len(words)]
    for c, e in zip(cuts, ends):
        out.append(c)
        end_t = words[e]["t"] if e < len(words) else words[-1]["end"]
        dur = end_t - t(c)
        pieces = max(1, round(dur / pace)) if dur > pace * 1.5 else 1
        pieces = min(pieces, (e - c) // 2)
        if pieces > 1 and e - c >= 4:
            for k in range(1, pieces):
                goal = t(c) + dur * k / pieces
                cands = range(c + 2, e - 1)
                if not cands:
                    break
                best = min(cands, key=lambda i: abs(t(i) - goal) - (0.5 if re.search(r"[,;:\u2014]$", words[i - 1]["w"]) else 0))
                if best not in out:
                    out.append(best)
    out = sorted(set(out))
    # merge shots under 0.4 s into the shot before (never across a forced cut)
    keep = [out[0]]
    for i, c in enumerate(out[1:], 1):
        nxt = out[i + 1] if i + 1 < len(out) else None
        end_t = words[nxt]["t"] if nxt is not None else words[-1]["end"] + 1.0
        if end_t - t(c) < 0.4 and c not in forced and c not in {b0 for b0, _ in beats_words}:
            continue
        keep.append(c)
    return keep


# ------------------------------------------------------------------ the director
class Director:
    def __init__(self, ep: dict, words: list[dict], sfx_dir: str):
        self.ep, self.words, self.sfx_dir = ep, words, sfx_dir
        self.shots: list[dict] = []
        self.side = 1
        self.pop_i = 0
        self.whoosh_i = 0
        self.seed = sum(ord(c) for c in ep["id"]) % 97

    # -- timing
    def fr(self, i: int) -> int:
        return round(self.words[i]["t"] * FPS)

    def has_sound(self, kind: str) -> bool:
        return kind in BUILTIN_SOUNDS or os.path.exists(os.path.join(self.sfx_dir, kind + ".wav"))

    def next_pop(self) -> str:
        for _ in POPS:
            p = POPS[self.pop_i % len(POPS)]
            self.pop_i += 1
            if self.has_sound(p):
                return p
        return "hit"

    def next_whoosh(self) -> str:
        for _ in WHOOSHES:
            w = WHOOSHES[self.whoosh_i % len(WHOOSHES)]
            self.whoosh_i += 1
            if self.has_sound(w):
                return w
        return "whoosh"

    # -- framings
    def frame(self, kind: str, beat: dict, place: dict, people: list, focus: int, k: int, whip=None, shake=None):
        st = STAGE[place["set"]]
        s = self.side
        self.side = -self.side
        drift = 0.9 * s
        if place["set"] == "aerialKingdoms":
            return cam([0, 0, -320 - 40 * k], [30 * s, 185, 60], push=0.12, whip=whip, shake=shake)
        if place["set"] == "volcano" and kind in ("wide", "empty", "reveal"):
            return cam([0, 55, -240], [6 * s, 4.5, 16], push=0.1, rise=1.5, whip=whip, shake=shake)
        ax, az = STAGE[place["set"]]["anchor"]
        if people:
            fx, fz, _ = people[focus]
        else:
            fx, fz = ax, az
        if kind == "close":
            return cam([fx, 4.7, fz], [fx + 1.6 * s, 4.8, fz + 8.0], push=0.05, whip=whip, shake=shake, drift=drift * 0.3)
        # angles the newer reference cuts to between the usual framings (chosen by the director, not by episodes)
        if kind == "xclose":  # the face fills the frame
            return cam([fx, 4.75, fz], [fx + 0.9 * s, 4.85, fz + 5.4], push=0.03, whip=whip, shake=shake, drift=drift * 0.15)
        if kind == "low":  # from about knee height, looking up at the face
            return cam([fx, 4.6, fz], [fx + 2.4 * s, 1.5, fz + 7.8], push=0.08, whip=whip, shake=shake, drift=drift * 0.3)
        if kind == "high":  # from above, looking down on the scene
            up = 11.5 if st["outdoor"] else 8.0
            return cam([fx, 3.4, fz], [fx + 2.5 * s, up, fz + 8.0], push=0.1, whip=whip, shake=shake, drift=drift * 0.5)
        if kind == "medium":
            return cam([fx, 4.0, fz], [fx + 3.0 * s, 4.4, fz + 12.0], push=0.2, whip=whip, shake=shake, drift=drift)
        if kind == "group" and len(people) > 1:
            xs = [p[0] for p in people]
            cx, cz = sum(xs) / len(xs), sum(p[1] for p in people) / len(people)
            half = (max(xs) - min(xs)) / 2 + 1.6
            dist = max(12.5, half / HALF_W * 1.05)
            return cam([cx, 4.0, cz], [cx + 1.5 * s, 4.6 + dist * 0.05, cz + dist], push=0.15, whip=whip, shake=shake, drift=drift)
        if kind == "reveal":
            p0 = [fx + 1.0 * s, 4.8, fz + 7.5]
            far = min(st["wide"], 26)
            p1 = [fx + 5 * s, 4.8 + far * 0.25, fz + far]
            return {"fov": 47, "keys": [{"u": 0, "pos": p0, "target": [fx, 4.6, fz]},
                                        {"u": 0.45, "pos": p1, "target": [fx, 4.6, fz - 2], "ease": "easeOutQuad"},
                                        {"u": 1, "pos": _lerp(p1, [fx, 4.6, fz], -0.04), "target": [fx, 4.6, fz - 2], "ease": "linear"}],
                    **({"shake": shake} if shake else {})}
        # wide / empty
        d = st["wide"]
        if d <= 16:  # a room: pull back only as far as the walls allow
            return cam([fx, 4.2, fz], [fx + 4 * s, 6.5, fz + d], push=0.15, whip=whip, shake=shake, drift=drift)
        tz = fz - (8 if kind == "empty" else 0)
        return cam([fx, 5.0, tz], [fx + 7 * s, 8 + d * 0.06, tz + d], push=0.22, whip=whip, shake=shake, drift=drift)

    # -- one beat
    def beat_shots(self, bi: int, beat: dict, b0: int, b1: int, cuts: list[int], prev_place: str | None):
        places, cast = self.ep["places"], self.ep["cast"]
        place = places[beat["at"]]
        set_id, time = place["set"], place.get("time", "day")
        st = STAGE[set_id]
        look, overrides, time_params = look_for(set_id, time)
        set_params = {**st.get("params", {}), **SET_PARAMS.get(set_id, {}), **time_params, **place.get("setParams", {})}
        who = beat.get("who", []) if set_id != "aerialKingdoms" else []
        shot_kind = beat.get("shot", "medium" if who else "empty")
        if not who and shot_kind not in ("empty", "wide"):
            shot_kind = "empty"
        moving = shot_kind in ("walk", "run")
        people = layout(len(who), st["anchor"]) if who and not moving else []
        face = beat.get("face", "neutralTalk")
        others = beat.get("others", "worried" if face in SCARED else "happyArcs")
        mood = beat.get("crowd", "calm" if st["outdoor"] and set_id in ("fireStreet", "waterStreet") else "none")
        fx_list = beat.get("fx", [])
        if time == "rain" and "rain" not in fx_list:
            fx_list = fx_list + ["rain"]

        seq = {"wide": ["wide", "medium", "high", "close", "low", "medium"],
               "medium": ["medium", "close", "high", "xclose", "low", "medium"],
               "close": ["close", "xclose", "medium", "low"], "reveal": ["reveal", "medium", "xclose", "close", "low"],
               "group": ["group", "close", "low", "close", "group"], "empty": ["empty", "wide"],
               "walk": ["walk"], "run": ["run"]}[shot_kind]
        if len(who) > 1 and shot_kind in ("medium", "close", "wide"):
            seq = [seq[0], "close", "group", "xclose", "low", "close"]  # overhead shots lose a group: single beats only
        if not who and not moving:  # nobody to frame: the medium/high/close angles would show bare ground
            seq = ["wide", "empty"] if shot_kind == "wide" else ["empty", "wide"]

        events = []
        for ev in beat.get("events", []):
            wi = self.find_word(ev["word"], b0, b1, ev.get("n", 1), bi)
            events.append((wi, ev))

        my_cuts = [c for c in cuts if b0 <= c < b1]
        for k, c in enumerate(my_cuts):
            e = my_cuts[k + 1] if k + 1 < len(my_cuts) else b1
            kind = seq[k] if k < len(seq) else seq[1 + (k - 1) % (len(seq) - 1)] if len(seq) > 1 else seq[0]
            focus = 0
            if kind in ("close", "xclose", "low") and len(who) > 1:
                focus = (k // 2) % len(who) if shot_kind == "group" else (k // 2) % len(who)
            new_place = k == 0 and prev_place is not None and prev_place != beat["at"]
            whip = None
            sound = None
            sfx: list[dict] = []
            if k == 0:
                if beat.get("whip") or (bi == 0) or (new_place and bi % 2 == 1):
                    whip = 9 * self.side
                    sfx.append({"type": self.next_whoosh(), "at": 0})
                elif new_place and self.has_sound("transition"):
                    sfx.append({"type": "transition", "at": 0, "gain": -3})
                if beat.get("sound"):
                    snd = beat["sound"]
                    if snd in BUILTIN_SOUNDS:
                        sound = snd
                    elif snd.startswith("riser"):
                        lead = {"riser": 1.84, "riser_burst": 2.31, "riser_fear": 7.15}.get(snd, 1.84)
                        sfx.append({"type": snd, "at": 0, "lead": lead})
                    else:
                        sfx.append({"type": snd, "at": 0})
                elif kind in ("reveal", "close") and face in SHOCK:
                    sound = "hit"
            shake = None
            shot_events = [(wi, ev) for wi, ev in events if c <= wi < e]
            if kind in ("close", "xclose", "low") and len(who) > 1:
                # a tight shot that lands on a label's word frames the person the label belongs to
                owner = next((ev["who"] for _, ev in shot_events if ev.get("label") and ev.get("who") in who), None)
                if owner is not None:
                    focus = who.index(owner)
            for wi, ev in shot_events:
                if ev.get("shake"):
                    shake = (shake or []) + SHAKE_FN[ev["shake"]](self.fr(wi) - self.fr(c))
            if moving:
                shot = self.moving_shot(kind, who, face, c, e, set_id, mood, k)
            else:
                camera = self.frame(kind, beat, place, people, focus, k, whip=whip, shake=shake)
                actors = []
                for i, (ch, (x, z, yaw)) in enumerate(zip(who, people)):
                    a = {"character": ch, "pos": [round(x, 2), round(z, 2)], "yaw": yaw,
                         "faces": [{"f": 0, "v": face if i == 0 else others}]}
                    g = beat.get("gesture") if i == 0 else None
                    held = any(f in HAND_FX for f in fx_list) and (i == 0 or "handflames" in fx_list)
                    if held:
                        g = "reachForward"
                    if g:
                        a["clips"] = [{"clip": g, "word": b0} if c == b0 and not held else {"clip": g, "at": -20}]
                    if beat.get("talk") and i == 0:
                        a["talk"] = [c, e - 1]
                    if face in SCARED and i == 0:
                        a["look"] = [0, -0.04]
                    actors.append(a)
                shot = {"actors": actors, "camera": camera}
                cr = crowds_for(set_id, st["anchor"], mood, self.seed + bi)
                if cr:
                    shot["crowds"] = cr
            # events that land in this shot (and their lasting state for later shots of the beat)
            vfx = self.beat_fx(fx_list, set_id, people, who, time, c)
            for wi, ev in events:
                if wi >= e:
                    continue
                local = self.fr(wi) - self.fr(c)
                tgt = ev.get("who", who[0] if who else None)
                if tgt is not None and tgt not in who:
                    raise EpisodeError(f"beat {bi + 1}: event on '{ev['word']}' names '{tgt}', who is not in this beat")
                idx = who.index(tgt) if tgt is not None else None
                if wi >= c:  # starts in this shot
                    if idx is not None and not moving:
                        a = shot["actors"][idx]
                        if ev.get("face"):
                            a["faces"].append({"word": wi, "v": ev["face"]})
                        if ev.get("gesture"):
                            a.setdefault("clips", []).append({"clip": ev["gesture"], "word": wi})
                    if ev.get("sound"):
                        snd = ev["sound"]
                        if snd in BUILTIN_SOUNDS and local == 0:
                            sound = snd
                        elif snd == "pop":
                            sfx.append({"type": self.next_pop(), "word": wi})
                        elif snd in BUILTIN_SOUNDS:
                            sfx.append({"type": snd, "word": wi})
                        else:
                            sfx.append({"type": snd, "word": wi, **({"lead": 1.84} if snd == "riser" else {})})
                    elif ev.get("face") or ev.get("fx"):
                        sfx.append({"type": self.next_pop(), "word": wi, "gain": -3})
                    if ev.get("shake") == "impact" and not ev.get("sound"):
                        sfx.append({"type": "hit", "word": wi})
                else:  # happened earlier in the beat: keep its result
                    if idx is not None and not moving:
                        a = shot["actors"][idx]
                        if ev.get("face"):
                            a["faces"] = [{"f": 0, "v": ev["face"]}]
                        if ev.get("gesture") and ev["gesture"] not in ("pointUp", "wave"):
                            a["clips"] = [{"clip": ev["gesture"], "at": -10}]
                # a word floats over their head for the rest of the beat; not in a close shot of somebody else
                tight = not moving and kind in ("close", "xclose", "low")
                if ev.get("label") and idx is not None and people and not (tight and focus != idx):
                    x, z, _ = people[idx]
                    y = LABEL_Y - (0.4 if kind == "xclose" else 0)
                    vfx.append({"type": "label", "text": ev["label"], "pos": [x, y, z],
                                **({"appear": local} if wi >= c else {})})
                if ev.get("fx") in ("flame", "flameout") and idx is not None and people:
                    x, z, yaw = people[idx]
                    mine = [v for v in vfx if v.get("_hand") and v.get("_who") == idx]
                    vfx = [v for v in vfx if v not in mine]
                    if ev["fx"] == "flame":
                        extra = {"appear": local} if wi >= c else {}
                        vfx.append(self.hand_flame(x, z, yaw, HAND_FX["handflame"], idx, **extra))
                        a = shot["actors"][idx]
                        if not any(cl["clip"] == "reachForward" for cl in a.get("clips", [])):
                            a["clips"] = [{"clip": "reachForward", "word": wi} if wi >= c else {"clip": "reachForward", "at": -20}]
                    elif wi >= c:  # the flame goes out on the word; later shots have none
                        size = mine[0]["size"] if mine else HAND_FX["handflame"]
                        vfx.append(self.hand_flame(x, z, yaw, size, idx, vanish=local))
                elif ev.get("fx") and idx is not None and people:
                    x, z, _ = people[idx]
                    vfx = [v for v in vfx if not (v["type"] == "cloud" and v.get("_who") == idx)]
                    vfx.append(self.event_fx(ev["fx"], x, z, local if wi >= c else None, idx))
            vfx = [{k2: v2 for k2, v2 in v.items() if not k2.startswith("_")} for v in vfx] + props_for(set_id)
            if vfx:
                shot["vfx"] = vfx
            sfx += self.layers([v for v in vfx if v["type"] != "props"], mood, time)
            sfx = [x for x in sfx if self.has_sound(x["type"])]
            s = {"id": f"{len(self.shots) + 1:03d}_b{bi + 1}", "cue": c, "set": set_id, "look": look,
                 "shadow": copy.deepcopy(st["shadow"]), **shot}
            if set_params:
                s["setParams"] = copy.deepcopy(set_params)
            if overrides:
                s["lookOverrides"] = copy.deepcopy(overrides)
            if sound:
                s["sound"] = sound
            if sfx:
                s["sfx"] = sfx
            self.shots.append(s)

    def moving_shot(self, kind, who, face, c, e, set_id, mood, k):
        st = STAGE[set_id]
        ax, az = st["anchor"]
        frames = max(10, (self.fr(e) if e < len(self.words) else round((self.words[-1]["end"] + 1) * FPS)) - self.fr(c))
        speed = 0.46 if kind == "run" else 0.23
        dist = min(speed * frames, 40 if st["outdoor"] else 8)
        clip = "runLeaning" if kind == "run" else "walk"
        actors = []
        for i, ch in enumerate(who):
            x = ax + (i - (len(who) - 1) / 2) * 2.2
            z0 = az - dist - (1.2 if i % 2 else 0)
            actors.append({"character": ch, "pos": [round(x, 2), round(z0, 2)], "to": [round(x, 2), round(z0 + dist, 2)],
                           "faces": [{"f": 0, "v": face if i == 0 else ("worried" if face in SCARED else "happyArcs")}],
                           "clips": [{"clip": clip, "at": -100 - 7 * i}]})
        lead = actors[0]
        x0, z0 = lead["pos"]
        if k % 2 == 0:  # in front, backing away as they come
            camera = {"fov": 47, "keys": [{"u": 0, "pos": [x0 + 3.2, 4.3, z0 + 13], "target": [x0, 4.4, z0]},
                                          {"u": 1, "pos": [x0 + 3.2, 4.3, z0 + 13 + dist], "target": [x0, 4.4, z0 + dist], "ease": "linear"}]}
        else:  # from the side, travelling with them
            camera = {"fov": 47, "keys": [{"u": 0, "pos": [x0 + 12, 4.6, z0 + 2], "target": [x0, 4.2, z0]},
                                          {"u": 1, "pos": [x0 + 12, 4.6, z0 + 2 + dist], "target": [x0, 4.2, z0 + dist], "ease": "linear"}]}
        shot = {"actors": actors, "camera": camera}
        cr = crowds_for(set_id, st["anchor"], mood, self.seed + k, lane=True)
        if cr:
            shot["crowds"] = cr
        return shot

    def beat_fx(self, fx_list, set_id, people, who, time, c) -> list[dict]:
        ax, az = STAGE[set_id]["anchor"]
        out = []
        for f in fx_list:
            if f == "rain":
                out.append({"type": "rain", "count": 1700, "box": [44, 30, 24], "centre": [ax, 13, az - 10]})
            elif f == "embers":
                out.append({"type": "embers", "count": 320, "box": [60, 30, 60], "centre": [ax, 12, az - 8], "size": 0.16})
            elif f == "cloud" and people:
                x, z, _ = people[0]
                out.append(self.cloud(x, z, night=time == "night", idx=0))
            elif f == "clouds" and people:  # everyone gets a small white cloud that doesn't rain (the subject's own "cloud" wins)
                for i, (x, z, _) in enumerate(people):
                    if not (i == 0 and "cloud" in fx_list):
                        out.append(self.cloud(x, z, night=time == "night", idx=i, size=2.2, dark=0.04, rain=0))
            elif f == "flames":  # burning roofs: big roof fires with smoke, plus street-level fires behind the actors
                street = set_id in ("fireStreet", "waterStreet")
                roofs = [(-15, 15, 4), (-15, 15, -8), (-15, 16, -22), (-15, 16, -36), (-14, 15, -52)] if street else \
                        [(ax - 9, 1.5, az - 12), (ax + 8, 1.5, az - 16), (ax - 2, 1.5, az - 26)]
                size = (6.5 if time == "night" else 8.0) if street else (3.0 if time == "night" else 4.0)
                out += [{"type": "flame", "pos": list(p), "size": size, "light": 0} for p in roofs]
                out += [{"type": "steam", "pos": [p[0], p[1] + size * 1.4, p[2]], "count": 10, "spread": 4, "rise": 18, "size": 9,
                         "color": "#2e2624", "opacity": 0.55} for p in roofs]
                if street:
                    ground = [(ax - 3.5, 0, az - 13), (ax + 4, 0, az - 17)]  # inside a medium/close frame, behind the actors
                    out += [{"type": "flame", "pos": list(p), "size": 5.5, "light": 6, "reach": 18} for p in ground]
                    out += [{"type": "steam", "pos": [p[0], 6, p[2]], "count": 8, "spread": 3, "rise": 14, "size": 7,
                             "color": "#2e2624", "opacity": 0.5} for p in ground]
            elif f in ("steam", "smoke"):
                color, op = ("#e6e2de", 0.55) if f == "steam" else ("#2e2624", 0.55)
                out.append({"type": "steam", "pos": [ax - 6, 2, az - 14], "count": 20, "spread": 10, "rise": 12, "size": 10,
                            "color": color, "opacity": op})
            elif f in HAND_FX:
                holders = people if f == "handflames" else people[:1]
                for i, (x, z, yaw) in enumerate(holders):
                    out.append(self.hand_flame(x, z, yaw, HAND_FX[f], i))
            elif f == "erupt":
                pass  # handled through setParams for the volcano set
        return out

    @staticmethod
    def hand_flame(x, z, yaw, size, idx, **kw):
        r = math.radians(yaw)
        hx, hz, hy = HAND
        return {"type": "flame", "pos": [round(x + hx * math.cos(r) + hz * math.sin(r), 2), hy,
                                         round(z - hx * math.sin(r) + hz * math.cos(r), 2)],
                "size": size, "light": 2 if size > 0.6 else 1, "_who": idx, "_hand": True, **kw}

    def cloud(self, x, z, night=False, idx=0, **kw):
        v = {"type": "cloud", "pos": [x, 7.3, z], "size": 3.0, "dark": 0.3, "_who": idx, **kw}
        if night:
            v["glow"] = 0.22
        return v

    def event_fx(self, kind, x, z, local, idx):
        if kind == "jet":
            return {"type": "jet", "from": [x + 1.2, 3.6, z + 0.8], "dir": [0.2, 0.05, 1], "length": 10,
                    "start": (local or 0) + 10}
        extra = {}
        if local is not None:
            extra = {"appear": local} if kind == "cloud" else {"pour": local} if kind == "pour" else {"vanish": local}
            if kind != "cloud":
                extra["size"] = 3.0
        return self.cloud(x, z, idx=idx, **extra)

    def layers(self, vfx, mood, time: str = "day") -> list[dict]:
        out, kinds = [], {v["type"] for v in vfx}
        # a quiet bed of the world itself (birds by day, crickets at night), only if the file is in engine/sfx
        out.append({"type": AMBIENCE.get(time, "amb_day"), "at": 0, "dur": "shot", "gain": -6})
        if "rain" in kinds:
            out.append({"type": "rain_heavy", "at": 0, "dur": "shot", "gain": 0})
        if "flame" in kinds:
            out.append({"type": "fire", "at": 0, "dur": "shot", "gain": -7})  # hand flames are small: a crackle, not a bonfire
        if mood == "panic":
            out.append({"type": "crowd_panic", "at": 0, "dur": "shot", "gain": -2})
        if mood == "cheer":
            out.append({"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": 0})
        return out

    def find_word(self, word: str, b0: int, b1: int, n: int, bi: int) -> int:
        target, seen = norm(word), 0
        for i in range(b0, b1):
            if norm(self.words[i]["w"]) == target:
                seen += 1
                if seen == n:
                    return i
        raise EpisodeError(f"beat {bi + 1}: the event word '{word}' is not in what this beat says")

    def faces_alive(self):
        """no face holds still for more than about a second: add the paired expression half-way through"""
        for i, s in enumerate(self.shots):
            nxt = self.shots[i + 1]["cue"] if i + 1 < len(self.shots) else len(self.words) - 1
            if self.fr(nxt) - self.fr(s["cue"]) < 34 or nxt - s["cue"] < 2:
                continue
            for a in s["actors"]:
                if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
                    a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
                    if nxt - s["cue"] >= 6:
                        a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})


def beat_ranges(ep: dict) -> tuple[list[tuple[int, int]], set[int]]:
    """word range of every beat, and the word indices where a '/' forces a cut"""
    ranges, forced, i = [], set(), 0
    for beat in ep["beats"]:
        parts = beat["say"].split("/")
        start = i
        for k, part in enumerate(parts):
            if k and tokens(part):
                forced.add(i)
            i += len(tokens(part))
        if i == start:
            raise EpisodeError(f"beat starting '{beat['say'][:30]}' has no words")
        ranges.append((start, i))
    return ranges, forced


def script_of(ep: dict) -> str:
    return " ".join(re.sub(r"\s*/\s*", " ", b["say"]).strip() for b in ep["beats"])


def check_episode(ep: dict) -> list[str]:
    """problems the JSON schema cannot see: references between parts of the file"""
    errs = []
    for key, place in ep.get("places", {}).items():
        if place.get("set") not in SETS:
            errs.append(f"place '{key}': unknown set '{place.get('set')}'")
    for n, beat in enumerate(ep.get("beats", []), 1):
        if beat.get("at") not in ep.get("places", {}):
            errs.append(f"beat {n}: place '{beat.get('at')}' is not in places")
        for ch in beat.get("who", []):
            if ch not in ep.get("cast", {}):
                errs.append(f"beat {n}: '{ch}' is not in the cast")
        if beat.get("who") and ep.get("places", {}).get(beat.get("at"), {}).get("set") == "aerialKingdoms":
            errs.append(f"beat {n}: aerialKingdoms is a bird's-eye map with no people; put {beat['who']} somewhere else")
        for ev in beat.get("events", []):
            if ev.get("who") and ev["who"] not in beat.get("who", []):
                errs.append(f"beat {n}: event on '{ev.get('word')}' names '{ev['who']}', who is not in this beat")
            if (ev.get("face") or ev.get("gesture") or ev.get("fx")) and not beat.get("who"):
                errs.append(f"beat {n}: event on '{ev.get('word')}' needs someone in 'who'")
            if norm(ev.get("word", "")) not in [norm(w) for w in tokens(beat["say"])]:
                errs.append(f"beat {n}: event word '{ev.get('word')}' is not in what this beat says")
    return errs


def direct(ep: dict, words: list[dict], sfx_dir: str, audio: str, pace: float = 1.0, captions: str = "phrase") -> dict:
    """the engine's story.json for this episode"""
    errs = check_episode(ep)
    if errs:
        raise EpisodeError("; ".join(errs))
    ranges, forced = beat_ranges(ep)
    if ranges[-1][1] != len(words):
        raise EpisodeError(f"the beats have {ranges[-1][1]} words but the narration has {len(words)}")
    cuts = plan_cuts(ranges, forced, words, pace)
    d = Director(ep, words, sfx_dir)
    prev = None
    for bi, (beat, (b0, b1)) in enumerate(zip(ep["beats"], ranges)):
        d.beat_shots(bi, beat, b0, b1, cuts, prev)
        prev = beat["at"]
    d.faces_alive()
    story = {"audio": audio, "names": ep.get("names", []), "sfx": ep.get("loud", []), "endHoldFrames": 32, "captionStyle": captions,
             "width": W, "height": H, "shots": d.shots}
    for s in story["shots"]:  # the volcano erupts in any shot whose beat asks for it
        bi = int(s["id"].split("_b")[1]) - 1
        if "erupt" in ep["beats"][bi].get("fx", []) and s["set"] == "volcano":
            s.setdefault("setParams", {})["erupt"] = True
    return story
