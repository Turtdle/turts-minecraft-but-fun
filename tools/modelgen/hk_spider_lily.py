"""HK416 Spider Lily. Regenerate with python tools/modelgen/hk_spider_lily.py."""
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw

from gun_skins import curve, export, side_point


def lily(d, rng, x, y, radius, vivid):
    """Recurved petals and fine red filaments, projected across the receiver sections."""
    dark, base, high, pollen = (("#550820", "#d51130", "#ff5937", "#ffbc73") if vivid else
                                ("#330b23", "#83122c", "#c32434", "#ee6857"))
    for j in range(10):
        phase = j * pi / 5 + rng.uniform(-.15, .15)
        r = radius * rng.uniform(.66, 1.2)

        def p(t, offset):
            return (x + r*(t*cos(phase) - offset*sin(phase)),
                    y + r*(t*sin(phase) + offset*cos(phase)))

        tip = p(.84, -.22)
        top = curve(p(0, 0), p(.47, .27), p(1.2, -.49), tip)
        bottom = curve(tip, p(1.01, -.22), p(.31, .41), p(0, 0))
        d.polygon(top + bottom, base, dark)
        d.line(top[6:24], high, 2)
        d.line(bottom[5:26], "#4a1022", 1)
        stem = curve(p(0, 0), p(.48, .35), p(1, .44), p(1.15, -.2))
        d.line(stem, base, 1)
        u, v = stem[-1]
        d.ellipse((u-1, v-1, u+1, v+2), pollen)
    d.ellipse((x-4, y-4, x+4, y+4), dark)
    d.ellipse((x-1, y-2, x+1, y+2), pollen)


def artwork():
    canvas = Image.new("RGB", (896, 320), "#0b1628")
    d = ImageDraw.Draw(canvas)
    rng = Random(593)
    for j in range(220):
        # Midnight blue enamel with a reflected band running along the upper receiver.
        glow = max(0, 1 - abs(j - 59) / 75)
        d.line((0, j, 895, j), (9+int(8*glow), 16+int(20*glow), 29+int(29*glow)))
    for start, end, y in ((140, 383, 36), (660, 824, 44)):
        for j in range(91):
            k = max(0, 1 - abs(j-22)/60)
            d.line((start, j+y, end, j+y), (18+int(13*k), 30+int(66*k), 46+int(79*k)))
        for x in range(start+6, end-17, 35):
            d.polygon([(x, y+17), (x+18, y+28), (x+29, y+52), (x+15, y+32)], "#3c7f9d")
            d.polygon([(x, y+78), (x+5, y+61), (x+24, y+43), (x+14, y+60)], "#23354e")
            d.line((x, y+88, x+29, y+46), "#365373", 2)
        for j in range(4):
            d.line(curve((start, y+74), (start+55, y+30+j*3), (end-42, y+87), (end, y+29)),
                   "#71314a" if j < 2 else "#ce273c", 1)
    for i in range(310):
        x, y = rng.randint(169, 827), rng.randint(55, 119)
        if 574 <= x < 666:
            continue
        r = rng.choice([1, 1, 1, 2, 2, 3])
        d.polygon([(x-r, y+r), (x, y-r), (x+2*r, y-2*r), (x+r, y+r)],
                  rng.choice(("#92142f", "#9e2337", "#ff2b37", "#d42b33")))
    for x, y, r, vivid in [(530, 91, 30, False), (474, 75, 30, False),
                           (457, 122, 33, False), (412, 94, 31, False),
                           (500, 136, 19, False), (420, 126, 47, True)]:
        lily(d, rng, x, y, r, vivid)
    for x in (380, 384, 570):
        d.line((x, 30, x, 125), "#947457" if x == 380 else "#0b121c", 2)
    return canvas.load()


def painter():
    art = artwork()

    def pixel(bone, cube, face, i, j, w, h, base):
        side = face in ("west", "east")
        u, v = i/w, j/h
        shade = {"up": 1.15, "down": .6, "north": .74, "south": .78}.get(face, 1)
        if bone in ("magazine_default", "grip", "rear_sight") or (
                bone == "stock_default" and cube.material == "rubber"):
            if bone == "magazine_default":
                rgb = (97, 94, 89)
                if side:
                    shade *= (.58, .88, 1.10, 1.08, 1, 1, .99, .98)[int(u*24) % 8]
                    if min(i, w-i) < 3:
                        shade *= .56
                    if cube.origin[1] < 0 and h-10 < j < h-6 and i % 5 < 3:
                        rgb = (211, 211, 191)
            else:
                rgb = (217, 221, 208)
                if bone == "grip" and side:
                    if .32 < u < .68 and .16 < v < .9:
                        shade *= (.56, .81, .92, .74)[(i+j) % 4]
                    else:
                        shade *= (.67, .82, 1.06, 1.08, .98, .97, .95, .85)[j % 8]
            shade *= 1.06 - .18*u
        elif bone == "muzzle_default" or (bone == "stock_default" and cube.material == "barrel_steel"):
            rgb = (197, 155, 85)
            shade *= (1, 1.28, 1.14, 1, .73, .58, .68, .8)[int(v*8)]
            if side and (i % 16) < 2:
                shade *= .64
        elif bone in ("handguard", "receiver", "stock_default", "bolt", "charging_handle"):
            if side:
                x, y = side_point(cube, face, i, j, w, h)
                rgb = art[x, y]
                if bone == "handguard" and cube.material == "phosphate":
                    rgb = (156, 143, 110)
                if bone == "bolt":
                    shade *= .74
            else:
                rgb = (17, 47, 68) if bone != "receiver" else (12, 23, 41)
            if cube.pattern == "rails":
                shade *= .55 if (i if side else j) % 14 < 3 else 1.12
        else:
            return None
        if j == 0:
            shade += .42
        if j == h-1 or i in (0, w-1):
            shade *= .69
        return tuple(min(255, int(c*shade)) for c in rgb)

    return pixel


if __name__ == "__main__":
    export("hk416", "spider_lily", painter(), scale=32)
