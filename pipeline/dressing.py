"""Set dressing: plain matte blocks that make each set look lived in (market stalls, barrels, banners, a kitchen's
shelves and stove). Added to every shot of that set as a "props" effect. Positions are in studs for the engine's
sets, behind or beside where the director stands people."""


def _stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot),
            dict(shape="box", pos=[x, 2.75, z], size=[4.4, 0.3, 2.4], color="#c9a878", rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot),
            dict(shape="box", pos=[x - 1, 3.2, z], size=[0.9, 0.7, 0.9], color="#d84a3a"),
            dict(shape="box", pos=[x + 0.6, 3.2, z], size=[1.1, 0.6, 0.9], color="#e8b83a")]


def _barrel(x, z):
    return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"),
            dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]


def _banner(x, z, col):
    return [dict(shape="cyl", pos=[x, 5, z], size=[0.14, 10], color="#4a3a30"),
            dict(shape="box", pos=[x + 0.9, 8.2, z], size=[1.7, 3.2, 0.08], color=col)]


def _crates(x, z):
    return [dict(shape="box", pos=[x, 0.7, z], size=[1.4, 1.4, 1.4], color="#8a6a48", rotY=20),
            dict(shape="box", pos=[x + 0.2, 1.9, z - 0.1], size=[1.0, 1.0, 1.0], color="#9a7a54", rotY=-15)]


STREET = (_stall(-6.6, -24, "#c8382c", 8) + _stall(8.5, -32, "#2f8f83", -10) + _stall(-6.2, -52, "#e8b83a", 5)
          + _barrel(-8.4, -3) + _barrel(-7.2, -3.6) + _barrel(10, -15) + _banner(-8.8, -12, "#c8382c")
          + _banner(-8.8, -40, "#2f8f83") + _banner(12, -24, "#e8b83a") + _crates(-7.8, -9))

PLAZA = (_stall(-10.5, -16, "#c8382c", 20) + _stall(11, -18, "#2f8f83", -20) + _barrel(-6.5, -22) + _barrel(-5.2, -23)
         + _barrel(8, -24) + _banner(-13.5, -24, "#e8b83a") + _banner(13.5, -24, "#c8382c") + _crates(13, -10))

KITCHEN = [
    dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"),        # dresser
    dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
    dict(shape="box", pos=[-10.5, 2.1, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
    dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"),            # stove
    dict(shape="cyl", pos=[2.4, 3.55, -9.8], size=[0.6, 0.7], color="#b0b4ba"),             # pot
    dict(shape="cyl", pos=[3.8, 3.45, -9.8], size=[0.45, 0.5], color="#c8502a"),            # kettle
    dict(shape="box", pos=[-3, 7.2, -10.8], size=[2.6, 2, 0.15], color="#e8d8a8"),          # picture frame
    dict(shape="box", pos=[-3, 7.2, -10.72], size=[2.0, 1.4, 0.1], color="#5a8ab0"),
    dict(shape="cyl", pos=[8, 0.9, -9.6], size=[0.8, 1.8, 0.7], color="#6a4a30"),
    dict(shape="box", pos=[10.5, 1.0, -9.6], size=[2, 2, 2], color="#9a7a54", rotY=12),
    dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"),             # rug
    dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a"),
    dict(shape="cyl", pos=[-2, 10.6, -5], size=[0.05, 2.6], color="#2a2420"),               # lamp
    dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.5),
    dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"),        # shelf with jars
    dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"),
    dict(shape="cyl", pos=[8.6, 5.0, -10.6], size=[0.35, 0.6], color="#d8d0c0"),
    dict(shape="cyl", pos=[9.7, 5.15, -10.6], size=[0.3, 0.9], color="#5a8a4a"),
]

DRESS = {"fireStreet": STREET, "waterStreet": STREET, "tabletPlaza": PLAZA, "kitchen": KITCHEN}

# the plaza's sign board carries letters; it is moved out of sight so no stray text shows up
SET_PARAMS = {"tabletPlaza": {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92",
                                       "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}}


def props_for(set_id: str) -> list[dict]:
    items = DRESS.get(set_id)
    return [{"type": "props", "items": [dict(i) for i in items]}] if items else []
