"""Starlit Odyssey AK-47. Run python tools/modelgen/ak_starlit_odyssey.py."""
from math import cos, exp, sin
from random import Random

from PIL import Image, ImageDraw

from gun_skins import curve, export, side_point


INK = "#10152c"
AZURE = "#4271ff"
CYAN = "#69ecff"
GOLD = "#e1b55e"
SHINE = "#fff5b8"


def star(d, x, y, radius):
    def points(r):
        return [(x+r*cos(i*.785398)*(.29 if i % 2 else 1),
                 y+r*sin(i*.785398)*(.29 if i % 2 else 1)) for i in range(8)]
    d.polygon(points(radius), SHINE, GOLD)
    d.polygon(points(radius*.76), "#af6c2f")
    d.polygon(points(radius*.56), "#6b4933")
    d.polygon(points(radius*.42), "#fffada")
    d.polygon(points(radius*.31), CYAN)


def artwork():
    canvas = Image.new("RGB", (896, 320))
    px = canvas.load()
    rng = Random(853)
    for x in range(canvas.width):
        for y in range(canvas.height):
            # Sweep from an azure fore-end into a deep blue stock.
            band = exp(-((y-70-11*sin(x*.028))/42)**2)
            k = max(.12, min(.96, (647-x)/385))*.57 + band*.46
            noise = rng.uniform(-3, 3)
            px[x, y] = (int(9+38*k+noise), int(13+70*k+noise), int(39+184*k+noise))
    d = ImageDraw.Draw(canvas)
    for _ in range(430):
        x, y = rng.randint(170, 870), rng.randint(33, 291)
        color = rng.choice((CYAN, SHINE, "#89b1ff", "#c5ceff"))
        d.point((x, y), color)
        if rng.random() < .18:
            d.line((x-1, y, x+1, y), color)
            d.line((x, y-1, x, y+1), color)

    def trail(p, q, r, s, color, width, dot=False):
        path = curve(p, q, r, s)
        d.line(path, color, width, joint="curve")
        if dot:
            x, y = s
            d.ellipse((x-3, y-3, x+3, y+3), color)

    # Crest and the horizontal beam under the sight rib.
    d.polygon([(180, 101), (347, 101), (390, 121), (478, 143), (210, 143)], INK)
    d.line(((181, 98), (342, 98), (389, 122), (504, 144)), GOLD, 5)
    d.line(((186, 96), (343, 96), (389, 120), (509, 143)), SHINE, 1)
    trail((162, 65), (303, 58), (386, 66), (591, 54), AZURE, 12)
    trail((162, 65), (303, 58), (386, 66), (591, 54), CYAN, 3)
    trail((214, 81), (364, 79), (500, 72), (630, 78), "#47a5ff", 10)
    trail((230, 81), (364, 79), (500, 72), (630, 78), "#e0ffff", 3)
    d.line((253, 88, 587, 83), CYAN)
    star(d, 454, 76, 25)
    trail((368, 100), (377, 123), (396, 105), (404, 128), CYAN, 3, True)
    trail((630, 69), (660, 99), (680, 99), (727, 102), CYAN, 2, True)
    trail((662, 54), (713, 90), (753, 91), (796, 75), AZURE, 3)
    # Scalloped gold shoulder guard, crescent and constellation on the dark stock.
    d.polygon([(678, 137), (785, 102), (847, 60), (878, 59), (878, 213),
               (792, 190), (777, 156)], "#725033")
    trail((667, 129), (773, 127), (816, 118), (854, 60), GOLD, 6)
    trail((667, 127), (773, 125), (816, 116), (854, 58), SHINE, 2)
    d.polygon(curve((670, 131), (762, 125), (827, 133), (818, 184))
              + [(794, 184), (691, 139)], INK)
    trail((670, 131), (762, 125), (827, 133), (818, 184), "#6dc4ff", 3)
    trail((697, 138), (767, 136), (785, 159), (798, 174), "#3e5fc8", 2, True)
    # A second star on the rubber grip and a luminous inset at the magazine mouth.
    d.line((539, 118, 570, 170, 593, 188), GOLD, 3)
    star(d, 570, 199, 25)
    trail((421, 112), (398, 166), (391, 210), (327, 258), AZURE, 8)
    trail((421, 112), (398, 166), (391, 210), (327, 258), CYAN, 3)
    trail((451, 117), (453, 167), (432, 214), (358, 287), GOLD, 5)
    d.polygon([(419, 128), (447, 128), (439, 178), (420, 171)], GOLD)
    d.polygon([(425, 128), (436, 128), (435, 157), (425, 168)], "#a1fbff")
    d.ellipse((427, 108, 447, 128), CYAN, GOLD, 3)
    d.line((476, 121, 587, 116, 603, 104), GOLD, 3)
    return px


def painter():
    art = artwork()

    def pixel(bone, cube, face, i, j, w, h, base):
        if bone.startswith(("att_", "side_mount_", "flash_")):
            return None
        side = face in ("west", "east")
        u, v = i/w, j/h
        k = {"up": 1.08, "down": .67, "north": .84, "south": .81}.get(face, 1.06-v*.14)
        if bone == "muzzle_default" or bone == "barrel" and cube.material == "barrel_steel":
            rgb = (52, 185, 255)
            if j < h//4 or side and 0.46 < v < 0.6:
                rgb = (124, 251, 255)
            if side and i % 27 < 3:
                rgb = (35, 110, 205)
        elif (bone in ("front_sight", "rear_sight", "trigger", "charging_handle")
              or cube.material in ("butt_steel", "phosphate", "bolt_steel") and bone != "bolt"):
            rgb = (219, 172, 88)
            k *= (1.31, 1.19, 1, .76, .61, .85, 1.01, .56)[int(v*8)]
            if side and bone == "receiver" and cube.size[2] > 2 and min(i, j, w-i, h-j) > 5:
                rgb = (30, 47, 98)
        elif side:
            rgb = art[side_point(cube, face, i, j, w, h)]
        elif face == "up":
            rgb = art[int((16+cube.origin[2]+cube.size[2]*v)*32), 43+int(u*32)]
        else:
            rgb = (25, 39, 81)
        if face == "up" and i in (2, w-3) and cube.size[2] > 2:
            rgb = (255, 224, 124)
        if min(i, j, w-i-1, h-j-1) == 0:
            k *= 1.18 if j == 0 else .72
        return tuple(min(255, int(c*k)) for c in rgb)

    return pixel


if __name__ == "__main__":
    export("ak47", "starlit_odyssey", painter(), scale=32)
