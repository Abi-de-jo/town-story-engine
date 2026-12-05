"""time_shop: the shop that sells tomorrow (saved set; metadata in time_shop.json). Built 2026-12-05.

A cramped old curiosity shop at dusk. Behind the actors (y -6) a wooden counter with glowing golden tickets, a brass
register and a bell; behind it a back wall packed with clocks of every size and a big sign "TOMORROWS". Tall shelves
with hourglasses and jars of glowing tickets on both sides, a grandfather clock on screen-left, a door with a dusk
window on screen-right. Lighting: one warm hanging lamp over the counter (hard shadows), warm wall sconces, a cool
blue rim from the window. Indoor: every wall and the ceiling are cutaways.
"""
import math
import random

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat


def _lib(name, x, y, z=0.0, yaw=0.0, scale=1.0, rx=0.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (math.radians(rx), 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -12.0, 11.0, 12.0
    try:
        floor = _noise_mat("ts_floor", "#5a3420", "#4a2a18", scale=6.0, rough=0.45, bump=0.08)
    except Exception:
        floor = mat("ts_floor", "#5a3420", 0.45)
    plane("ts_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    B = Batch("ts_rug")                                                         # rug under the stage
    B.box((0, 0.5, 0.04), (14.0, 9.0, 0.08), mat("ts_rug", "#5a1414", 0.95))
    B.box((0, 0.5, 0.05), (12.6, 7.6, 0.08), mat("ts_rug_in", "#6e1a1a", 0.95))
    B.build()
    wall = mat("ts_wall", "#1f3b33", 0.85)          # deep bottle green
    panel = mat("ts_panel", "#3b1a0b", 0.6)          # dark wood wainscot
    trim = mat("ts_trim", "#b8860b", 0.35)           # brass trim
    wood = mat("ts_wood", "#5b2a12", 0.55)
    glow = emit_mat("ts_glow", "#ffc46b", 3.0)
    dusk = emit_mat("ts_dusk", "#ff9a62", 1.4)
    duskb = emit_mat("ts_duskb", "#6a4aa8", 1.2)

    def wall_group(name, center, size, p, n, extra=None):
        G = Batch(name)
        cx, cy = center
        G.box((cx, cy, 2.0), (size[0], size[1], 4.0), panel)
        G.box((cx, cy, 4.0 + (H - 4.0) / 2), (size[0], size[1], H - 4.0), wall)
        G.box((cx, cy, 4.05), (size[0] + 0.1, size[1] + 0.1, 0.18), trim)
        if extra:
            extra(G)
        cutaway(G.build(), p, n)

    def shelves(G, x, y, facing, w=5.0):
        d = 1.4
        off = facing * (d / 2 + 0.3)
        for z in (0.0, 2.2, 4.4, 6.6, 8.8):
            G.box((x, y + off, z + 0.1), (w, d, 0.2), wood)
        for sx in (-1, 1):
            G.box((x + sx * w / 2, y + off, 4.6), (0.25, d, 9.2), wood)
        r = random.Random(int(x * 7 + y))
        for z in (0.2, 2.4, 4.6, 6.8):
            for i in range(4):
                px = x - w / 2 + 0.7 + i * (w - 1.4) / 3 + r.uniform(-0.2, 0.2)
                kind = r.random()
                if kind < 0.45:                                                # jar of glowing tickets
                    G.cone((px, y + off, z), 0.45, 0.45, 1.1, mat("ts_jar", "#bfe3e8", 0.05), sides=10)
                    G.box((px, y + off, z + 0.4), (0.5, 0.5, 0.5), emit_mat("ts_jglow", "#fbbf24", 1.8))
                elif kind < 0.75:                                              # books
                    for j in range(3):
                        G.box((px - 0.3 + j * 0.3, y + off, z + 0.75), (0.25, 0.9, 1.3 + 0.2 * (j % 2)),
                              mat("ts_book%d" % j, ("#7c2d12", "#1e3a8a", "#065f46")[j], 0.7))
                else:                                                          # little clock
                    G.box((px, y + off, z + 0.55), (0.8, 0.6, 1.1), wood)
                    G.box((px, y + off + facing * 0.31, z + 0.7), (0.55, 0.02, 0.55), emit_mat("ts_cf", "#fef3c7", 0.6))

    def back(G):
        G.box((0, Y0 + 0.35, 10.0), (12.0, 0.3, 1.8), mat("ts_signbg", "#3b1a0b", 0.5))
        G.box((0, Y0 + 0.4, 10.0), (12.4, 0.2, 2.2), trim)
        G.box((0, Y0 + 0.45, 10.0), (12.0, 0.2, 1.8), mat("ts_signbg2", "#2a1208", 0.5))
        for (x, y_, z) in ((-11.5, 0, 9.5), (11.5, 0, 9.5)):                   # wall sconces
            G.box((x, Y0 + 0.5, z), (0.5, 0.6, 0.9), trim)
            G.box((x, Y0 + 0.8, z + 0.5), (0.5, 0.5, 0.6), glow)

    wall_group("ts_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("ts_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))

    def right(G):                                                              # door with a dusk window
        G.box((X1 - 0.4, 2.0, 3.6), (0.3, 4.4, 7.2), mat("ts_door", "#4a2410", 0.5))
        G.box((X1 - 0.55, 2.0, 4.8), (0.1, 3.0, 3.4), dusk)
        G.box((X1 - 0.56, 2.0, 6.0), (0.1, 3.0, 1.0), duskb)
        G.box((X1 - 0.6, 2.0, 4.8), (0.1, 0.18, 3.4), wood)
        G.box((X1 - 0.6, 2.0, 4.8), (0.1, 3.0, 0.18), wood)
        G.box((X1 - 0.6, 0.6, 3.4), (0.3, 0.3, 0.3), trim)                     # knob
    wall_group("ts_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall_group("ts_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    # sign text on the back wall
    try:
        K.text("TOMORROWS", (0, Y0 + 0.6, 9.55), 1.2, "#ffd27a", emit=2.2)
    except Exception:
        pass
    # clocks covering the back wall, every size
    r = random.Random(5)
    spots = [(-12.5, 6.8, 1.3), (-9.6, 7.6, 0.9), (-7.4, 6.2, 1.1), (-4.4, 7.4, 0.8), (-2.2, 6.0, 0.7),
             (2.3, 6.4, 0.9), (4.6, 7.5, 0.75), (7.4, 6.3, 1.15), (10.1, 7.4, 0.85), (12.6, 6.6, 1.25),
             (-11.0, 4.9, 0.6), (11.2, 4.8, 0.6), (-6.0, 8.6, 0.55), (6.2, 8.7, 0.55), (0.0, 7.4, 1.0)]
    for (x, z, s) in spots:
        _lib("wall_clock", x, Y0 + 0.1, z - 0.9 * s, 0, s)
    # side shelves (left wall) and right-back corner shelves
    for (x, y, yaw) in ((-14.4, -8.5, 90), (-14.4, -2.5, 90), (14.4, -8.5, -90)):
        G = Batch("ts_shelf_%d" % int(y))
        d = 1.4
        for z in (0.0, 2.2, 4.4, 6.6, 8.8):
            G.box((x, y, z + 0.1), (d, 5.0, 0.2), wood)
        for sy in (-1, 1):
            G.box((x, y + sy * 2.5, 4.6), (d, 0.25, 9.2), wood)
        rr = random.Random(int(y * 13 + x))
        for z in (0.2, 2.4, 4.6, 6.8):
            for i in range(3):
                py = y - 1.6 + i * 1.6 + rr.uniform(-0.2, 0.2)
                if rr.random() < 0.55:
                    G.cone((x, py, z), 0.45, 0.45, 1.1, mat("ts_jar", "#bfe3e8", 0.05), sides=10)
                    G.box((x, py, z + 0.4), (0.5, 0.5, 0.5), emit_mat("ts_jglow", "#fbbf24", 1.8))
                else:
                    for j in range(3):
                        G.box((x, py - 0.3 + j * 0.3, z + 0.75), (0.9, 0.25, 1.3 + 0.2 * (j % 2)),
                              mat("ts_book%d" % j, ("#7c2d12", "#1e3a8a", "#065f46")[j], 0.7))
        G.build()
    _lib("shop_counter", 0.0, -6.0, 0.0, 0)
    _lib("grandfather_clock", -10.5, -9.8, 0.0, 20)
    _lib("hourglass", 10.0, -10.2, 0.0, 0, 1.6)
    _lib("grandfather_clock", 11.2, -6.0, 0.0, -40, 0.9)
    # ceiling + one warm hanging lamp over the counter (hard key), sconce fill, cool window rim
    C = Batch("ts_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ts_ceiling", "#2a1208", 0.8))
    C.box((0, -3.5, H - 2.0), (0.08, 0.08, 4.0), mat("ts_chain", "#111111", 0.4))
    C.cone((0, -3.5, H - 4.4), 1.4, 0.3, 1.0, mat("ts_shade", "#1f3b33", 0.4), sides=16)
    C.box((0, -3.5, H - 4.55), (0.7, 0.7, 0.3), emit_mat("ts_bulb", "#ffd9a0", 6.0))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    L = K.area_light((0, -3.0, H - 4.8), (1.6, 1.6), 1500.0, "#ffbf75", shadow=True, square=True)
    S.point((-11.5, Y0 + 1.6, 9.8), "#ffb565", 160.0, 0.4)
    S.point((11.5, Y0 + 1.6, 9.8), "#ffb565", 160.0, 0.4)
    S.point((X1 - 2.0, 2.0, 5.0), "#7d8cff", 220.0, 1.2)                     # dusk window spill
    S.point((-6.0, 8.0, 7.0), "#6b7cff", 90.0, 2.0)                           # cool rim from camera-left
    S.point((0.0, 9.0, 6.5), "#ffd7a8", 420.0, 4.0)                           # soft face fill
    K.area_light((0, 9.5, 7.0), (14.0, 4.0), 260.0, "#ffe2c0", shadow=False, rot=(math.radians(-70), 0, 0))
