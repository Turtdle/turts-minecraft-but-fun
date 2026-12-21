"""Hand-drawn AWM finish based on Turt's uploaded side view.

Draw once in the unposed rifle's (z, y) plane. Both sides, the magwell, the
grip grooves and the fore-end belly sample the same design across UV seams.
"""
from math import cos, floor, pi, sin

from PIL import Image, ImageDraw

SCALE = 32
INK = "#472c29"
BRONZE = "#986039"
GOLD = "#e5b356"
LIGHT = "#fff2ad"


def coord(z, y):
    return round((z + 17) * SCALE), round((7 - y) * SCALE)


def engraving():
    art = Image.new("RGBA", (28 * SCALE, 8 * SCALE))
    pen = ImageDraw.Draw(art)

    def path(color, width, *pts):
        pen.line([coord(*p) for p in pts], color, round(width * SCALE / 16), joint="curve")

    def shape(color, *pts, edge=None):
        pen.polygon([coord(*p) for p in pts], color, edge, width=SCALE//16)

    def band(pts, width=10, base=BRONZE):
        for tone, size in ((INK, width), (GOLD, width - 2),
                           (base, width - 4), (LIGHT, 1)):
            path(tone, size, *pts)

    def jewel(z, y, radius):
        for tone, scale in ((INK, 1), (GOLD, .89), (BRONZE, .72),
                            (LIGHT, .54), ("#523747", .41), ("#c97144", .2)):
            r = radius * scale
            shape(tone, (z-r,y), (z,y+r), (z+r,y), (z,y-r))

    # Braided tails run along the comb, doubling back through the thumbhole.
    band([(-2,4.46), (9.48,4.46), (9.48,2.42), (8.25,1.06), (4.5,1.06)])
    band([(7.92,4.94), (7.92,2.3), (8.9,1.1), (9.84,.72)], 8)
    for sign in (-1, 1):
        path("#ffe59a", .5, *((i/32, 4.46 + .17 * sign * sin(i*pi/12))
                              for i in range(-32, 302)))
        path("#ffe59a", .5, *((i/32, 1.06 + .17 * sign * cos(i*pi/12))
                              for i in range(144, 258)))
        path("#ffe59a", .5, *((9.48 + .17 * sign * cos(i*pi/12), i/32)
                              for i in range(76, 140)))
    # End cap and a pair of turned hooks on the upper and lower tail.
    for y in (1.06, 4.04):
        band([(6.67,y+.36), (7.02,y+.12), (7.19,y-.21), (6.8,y-.34),
              (6.5,y-.06), (6.27,y-.16)], 6)
    jewel(5.03, 1.06, .41)
    for x in (1.73, 5.03, 8.63):
        jewel(x, 4.4, .58)
    jewel(8.63, 2.38, .81)
    # The grip has its own pitch. Let the knot terminate on the grip itself.
    band([(.4,4.16), (.4,1.16), (.98,.74), (1.58,1.16), (1.58,3.93)], 8)
    jewel(1, 1.69, .72)
    jewel(1, 3.15, .57)

    # Forked fire spreading out over the handguard.
    shape("#c23b1b", (-5.3,4.05), (-9,5.28), (-8.5,4.97), (-11.6,5.64),
          (-16.75,5.6), (-16.7,3.7), (-13.25,4.1), (-10,3.72), (-11.2,4.1))
    shape("#f18d21", (-5,4), (-10.1,5.05), (-12.42,5.13), (-15.8,5.46),
          (-13.71,4.85), (-16.6,4.22), (-12.89,4.38), (-11.47,4.07), (-8.3,4.28))
    shape("#ffd85d", (-4.05,4), (-8.86,4.9), (-12.9,4.83), (-11.09,4.69),
          (-13.6,4.48), (-9.9,4.36), (-10.53,4.1), (-8.16,4.31))
    shape("#fff8c3", (-4,4.03), (-8.06,4.66), (-10.89,4.56), (-8.17,4.43))
    fire = [(-4.28,3.93), (-5.55,4.07), (-6.95,4.41), (-8.42,4.6)]
    path("#ffb02a", 5, *fire)
    path("#fffac8", 3, *fire)
    for direction in (1, -1):
        path(LIGHT, 2, *((-6.4-i/32, 4.57 + direction*(.22+.32*sin(i/34)) + .12*cos(i/18))
                         for i in range(321)))
        path("#ffcf51", .5, *((-6.4-i/32, 4.57 + direction*(.30+.39*sin(i/34)) + .17*cos(i/18))
                               for i in range(321)))
    for z, y in ((-14,4.92), (-10.45,5.15), (-7.8,4.13), (-12,4.53), (-15,4.04)):
        path("#fff5a1", 1, (z-.2,y), (z+.2,y))
        path("#fff8ca", 1, (z,y-.17), (z,y+.17))

    # Coiled neck, mane and gilded swept-back horns.
    band([(-3.72,4.25), (-2.54,3.51), (-1.97,3.44), (-1.21,4.31),
          (-.52,4.71), (.22,4.61), (1.01,4.22)], 14, "#692f25")
    for i in range(12):
        x = -2.96 + .27*i
        y = 4.11 - .57*cos((x+2.39)*1.98)
        path("#ebb975", 1, (x-.14,y+.15), (x+.07,y), (x-.14,y-.15))
    shape("#8e3425", (-4,4.82), (-2.8,4.99), (-2.32,4.68), (-1.12,4.93),
          (-1.75,4.47), (-.86,4.27), (-2.5,4.04), (-1.92,3.69),
          (-2.83,3.75), (-2.78,3.33), (-3.87,3.76), edge=INK)
    shape(GOLD, (-3.83,4.61), (-2.47,5.04), (-1.49,4.92),
          (-2.37,4.81), (-3.19,4.4), edge=INK)
    path("#ffc976", 2, (-3.1,4.26), (-2.64,4.48), (-1.96,4.36))
    path("#e9a45c", 2, (-3.03,4.1), (-2.25,3.91))
    # Dark gape behind the teeth, long lower jaw curving around the flame.
    shape("#551d18", (-5.23,4.44), (-3.59,4.46), (-3.14,3.97), (-3.92,3.19),
          (-5.22,3.18), (-4.23,3.82), (-4.13,4.06), edge=INK)
    shape("#bc4525", (-3.3,4.16), (-3.53,3.57), (-4.3,3.15), (-5.63,3.04),
          (-5.28,3.42), (-4.53,3.52), (-4.01,3.8), edge=INK)
    path("#fa9150", 2, (-5.3,3.21), (-4.25,3.39), (-3.82,3.66))
    for x, h in ((-5.08,.26), (-4.78,.17), (-4.49,.23), (-4.24,.14)):
        tooth = [(x-.11,3.43), (x,3.47+h), (x+.14,3.48)]
        shape(LIGHT, *tooth)
        path(BRONZE, .5, *tooth)
        tooth = [(x-.1,4.37), (x,4.24-h), (x+.15,4.37)]
        shape("#fffacc", *tooth)
        path(BRONZE, .5, *tooth)
    # Bridge, raised snout, blazing eye under a gold brow.
    shape("#c64925", (-5.5,4.21), (-5.47,4.83), (-5.2,4.96), (-4.85,4.71),
          (-4.31,4.57), (-3.86,4.93), (-3.11,4.79), (-2.84,4.24),
          (-3.54,3.76), (-4.02,4.21), (-4.64,4.34), edge=INK)
    shape("#f39137", (-5.4,4.72), (-5.26,4.86), (-4.79,4.55), (-4.18,4.42),
          (-4.42,4.37), (-5.32,4.48))
    path(INK, 2, (-5.28,4.65), (-5.09,4.55))
    shape("#411320", (-4.18,4.53), (-3.33,4.74), (-3.83,4.14))
    shape("#fffba3", (-4.03,4.48), (-3.56,4.6), (-3.84,4.31))
    path(GOLD, 2, (-4.16,4.58), (-3.23,4.9))
    path("#ffb244", 2, (-3.77,4.09), (-3.28,4.36))
    path("#feeb85", .5, (-3.77,4.15), (-3.33,4.39))
    path("#e28f48", .5, (-4.81,4.54), (-4.32,4.45))
    path("#59221a", .5, (-3.83,4.51), (-3.81,4.37))
    path("#ffe58d", 1, (-3.99,4.62), (-3.49,4.81))
    for z, y in ((-4.27,4.4), (-5.26,4.39), (-5.05,4.45), (-2.87,4.01)):
        path(INK, .5, (z-.06,y), (z,y-.07), (z+.06,y))
    return art


SIDE = engraving()


def pixel(bone, cube, face, i, j, w, h, base):
    x0, y0, z0 = cube.origin
    sx, sy, sz = cube.size
    u, v = (i+.5)/w, (j+.5)/h
    side = face in ("east", "west")
    z = z0 + sz * (u if face == "west" else 1-u if side else
                   v if face == "up" else 1-v if face == "down" else float(face == "south"))
    y = y0 + sy * (1 if face == "up" else 0 if face == "down" else 1-v)
    mat = cube.material

    if mat in ("aw_green", "aw_green_dark") or (bone == "stock" and z0 == 3.5):
        if side:
            art = SIDE.getpixel(coord(z, y))
            if art[3]:
                return art[:3]
        # Warm vellum ground, with a darkening edge and fine flecks.
        grain = (i*107 + j*31 + i*j*19) % 13 - 6
        if z > -5.7 and side:
            # Emboss a repeating rosette wherever the parchment remains exposed.
            a = ((round(z*SCALE) + 5) % 11) - 5
            b = ((round(y*SCALE) + 5) % 11) - 5
            if abs(a) + abs(b) == 4 or a*a+b*b == 1:
                grain -= 24
            if abs(a) + abs(b) == 3:
                grain += 12
        if face == "down" or (side and y < (3.9 if z < -6.5 else .68)):
            return 167 + grain, 112 + grain, 53 + grain
        return 234 + grain, 210 + grain, 141 + grain

    scope = bone == "att_sniper_scope" and mat == "att_black" and not (-4.5 <= z0 <= -3)
    barrel = bone == "barrel" and z < -16.85
    pad = bone == "stock" and z0 >= 10
    if scope or barrel or pad:
        # Gold ferrules mark the scope ends, mounting rings and barrel threads.
        if scope or barrel:
            rings = (-9.91, -9.68, -7.56, -6.28, -1.23, .36, .59, 1.91) if scope else (-23.27, -17.28)
            d = min(abs(z-ring) for ring in rings)
            if d < .07:
                return 236, 213, 100
            if d < .13:
                return 137, 106, 47
        if not side and face not in ("up", "down") and not pad:
            return 64, 59, 47
        a = z if side or face in ("up", "down") else x0 + u*sx
        b = y if face not in ("up", "down") else x0 + u*sx
        if (floor((a+b)*2) + floor((a-b)*2)) % 2:
            return (128, 131, 43) if scope or pad else (161, 132, 54)
        return 51, 48, 45
    if mat == "mag_steel":
        return tuple(c + offset for c, offset in zip(base, (20, 13, -7)))
    return None


if __name__ == "__main__":
    from gun_skins import export
    export("awm", "sun_dragon", pixel, scale=SCALE)
