"""Wild Lotus AK-47. Draw a continuous botanical design across the articulated model.

    python tools/modelgen/wild_lotus.py
"""
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw

from gun_skins import curve, export, side_point


INK = "#34151b"
GOLD = "#d7a065"
GREEN = ("#35451b", "#808333", "#adb64a")
RED = ("#8f1e23", "#ed4328", "#ff995a")
PINK = ("#861038", "#ca2556", "#fc6575")
ROSE = ("#742342", "#b63762", "#f46986")
ORANGE = ("#b83414", "#ff8026", "#ffbc51")


class Botanical:
    """Coordinates are drawn at 32 units per model unit, in side elevation."""

    def __init__(self):
        self.canvas = Image.new("RGB", (896, 352), "#266648")
        self.draw = d = ImageDraw.Draw(self.canvas)
        self.rng = Random(714)
        # Woven green ground. Fine shaded tendrils run beneath the painted flowers.
        for y in range(-50, 390, 36):
            for x in range(-30, 925, 50):
                x += (y // 36 % 2) * 25
                for r, c in ((24, "#1f543e"), (17, "#347455"), (11, "#24583f")):
                    self.stroke((x, y-r), (x+r, y-r//2), (x+r, y+r//2), (x, y+r), c, 2)
                    self.stroke((x, y-r), (x-r, y-r//2), (x-r, y+r//2), (x, y+r), c, 2)
                d.ellipse((x-2, y-3, x+2, y+3), "#38805a")
        for coords, width in [(((206, 19), (281, 23), (274, 119), (391, 132)), 15),
                              (((647, 38), (741, 49), (688, 145), (823, 178)), 13),
                              (((620, 42), (741, 49), (672, 154), (806, 195)), 4),
                              (((872, 74), (807, 46), (876, 164), (811, 202)), 12),
                              (((391, 117), (395, 170), (357, 228), (310, 260)), 15)]:
            self.stroke(*coords, "#975933", width + 2)
            self.stroke(*coords, GOLD, width)
        for points in [
                ((180, 46), (298, 60), (286, 108), (282, 136)),
                ((281, 138), (301, 83), (233, 110), (218, 75)),
                ((282, 111), (288, 17), (354, 43), (322, 58)),
                ((275, 124), (442, 78), (361, 104), (561, 85)),
                ((400, 125), (405, 76), (500, 114), (576, 88)),
                ((546, 95), (492, 51), (409, 48), (421, 69)),
                ((546, 106), (470, 104), (424, 115), (389, 183)),
                ((597, 89), (726, 103), (640, 158), (800, 125)),
                ((798, 121), (677, 98), (729, 55), (773, 81)),
                ((780, 119), (851, 77), (851, 152), (850, 170)),
                ((559, 95), (560, 197), (601, 156), (564, 234)),
                ((420, 122), (431, 209), (358, 243), (333, 277)),
                ((400, 166), (373, 210), (395, 226), (421, 189))]:
            self.stroke(*points, INK, 5)
            self.stroke(*points, "#76362b", 2)
        for a, b, c, e, width in [
                (275, 98, 195, 58, 10), (268, 122, 196, 90, 14), (277, 111, 241, 65, 8),
                (284, 80, 299, 34, 6), (287, 91, 324, 74, 8), (250, 63, 207, 58, 6),
                (470, 80, 421, 53, 8), (448, 94, 402, 84, 7), (540, 90, 453, 127, 13),
                (594, 87, 677, 124, 15), (619, 87, 655, 68, 5), (618, 99, 673, 100, 6),
                (784, 120, 710, 84, 12), (776, 129, 713, 119, 11), (795, 121, 841, 83, 10),
                (786, 122, 747, 154, 8), (806, 136, 853, 170, 10), (819, 115, 859, 118, 7),
                (540, 113, 594, 229, 21), (552, 119, 580, 163, 10),
                (389, 199, 348, 278, 18), (403, 173, 425, 194, 5), (405, 172, 431, 147, 6),
                (390, 191, 368, 182, 5), (394, 207, 406, 218, 4)]:
            self.leaf(a, b, c, e, width)
        for x, y, size in [(214, 43, 5), (253, 48, 6), (331, 84, 7), (384, 75, 6),
                           (441, 67, 5), (473, 109, 6), (483, 85, 5), (417, 120, 4),
                           (656, 115, 6), (731, 77, 5), (754, 136, 6), (558, 201, 7),
                           (391, 210, 5), (367, 247, 4)]:
            self.berry(x, y, size)
        for x, y, r, palette in [(261, 95, 22, ROSE), (426, 105, 13, ROSE),
                                 (454, 86, 18, ORANGE), (494, 73, 23, ROSE),
                                 (406, 163, 18, ROSE), (394, 185, 11, ORANGE)]:
            self.flower(x, y, r, palette, 6, bud=True)
        self.flower(787, 116, 51, PINK, 6)
        self.flower(565, 89, 53, RED, 12)

    def stroke(self, p, q, r, s, color, width):
        self.draw.line(curve(p, q, r, s), color, width, joint="curve")

    def berry(self, x, y, r):
        d = self.draw
        d.ellipse((x-r, y-r, x+r, y+r), "#9f2f1d", INK)
        d.ellipse((x-r+1, y-r+1, x+r-2, y+r-3), "#e9572b")
        d.point((x-1, y+1), INK)
        d.line((x, y-r+2, x+2, y-r+3), "#ffc286")

    def leaf(self, x, y, x2, y2, width):
        dx, dy = x2-x, y2-y
        size = (dx*dx + dy*dy)**.5

        def p(t, side):
            bow = (side + .43 * sin(pi*t)) * width / size
            return x+t*dx-dy*bow, y+t*dy+dx*bow

        for sign in (-1, 1):
            outer = curve(p(0, 0), p(.18, sign*1.5+.4), p(.7, sign+.45), p(1, 0))
            inner = curve(p(1, 0), p(.7, .06), p(.33, .06), p(0, 0))
            self.draw.polygon(outer + inner, GREEN[sign > 0], INK)
            for i in range(4, 25, 3):
                self.draw.line([inner[33-i], outer[i]], "#586720" if sign < 0 else "#4c3818")
        self.draw.line(inner, "#c0ac5a", 1)

    def flower(self, x, y, size, palette, count, bud=False):
        d, rng = self.draw, self.rng
        for j in (*range(0, count, 2), *range(1, count, 2)):
            angle = j * 2 * pi / count + .14 + rng.uniform(-.12, .12)
            dx, dy = cos(angle), sin(angle)
            radius = size * rng.uniform(.84, 1.18)
            width = size * (.4 if count == 12 else .48)
            twist = rng.uniform(-.4, .4)

            def p(t, side):
                return (x + radius*dx*t - width*dy*side, y + radius*dy*t + width*dx*side)

            left = curve(p(0, 0), p(.35, -1.25), p(.75, -1.1 if bud else -.42), p(1, twist))
            right = curve(p(1, twist), p(.85, 1.2 if bud else .4), p(.24, .83), p(0, 0))
            fold = curve(p(.07, 0), p(.37, -.55), p(.65, -.2), p(1, twist))
            d.polygon(left + right, palette[0], INK)
            d.polygon(fold + right, palette[1], INK)
            self.stroke(p(.32, .1), p(.53, .22), p(.63, .1), p(.89, twist), palette[2], 1)
            for k in range(4):
                d.point(p(rng.uniform(.2, .68), rng.uniform(-.3, .23)), INK)
        for _ in range(max(8, int(size*.65))):
            angle = rng.random() * 2 * pi
            r = size * rng.uniform(.13, .46)
            a, b = x + r*cos(angle), y + r*sin(angle)
            d.line((x, y, a, b), INK, 3)
            d.line((x, y, a, b), "#ecb46d")
            d.ellipse((a-1.8, b-2.4, a+1.8, b+2.4), "#ffdc9b", INK)


def painter():
    art = Botanical().canvas.load()

    def pixel(bone, cube, face, i, j, w, h, base):
        if bone.startswith(("att_", "side_mount_", "flash_")) or cube.material == "port":
            return None
        if bone == "trigger" or bone == "receiver" and cube.origin[1] < 3:
            return 197, 138, 87
        if bone == "barrel" and cube.material == "barrel_steel" and cube.origin[1] < 6:
            return 63, 43, 39
        if face in ("west", "east"):
            rgb = art[side_point(cube, face, i, j, w, h)]
            k = 1.17 - j/h*.19
        else:
            rgb = art[int((16+cube.origin[2]+cube.size[2]*j/h)*32) % 160, 25+i % 28]
            k = 1.16 if face == "up" else .71 if face == "down" else .85
        if bone == "barrel" or bone.endswith("_sight"):
            rgb = art[(i+36) % 142, (j+45) % 89]
        if j == 0:
            k += .17
        if i in (0, w-1) or j == h-1:
            k *= .75
        return tuple(min(255, int(ch*k)) for ch in rgb)

    return pixel


if __name__ == "__main__":
    export("ak47", "wild_lotus", painter(), scale=32)
