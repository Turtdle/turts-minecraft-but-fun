"""Generate the two AWM panel finishes, including the stock sniper optic.

    python tools/modelgen/awm_panels.py
"""
from math import sin

from PIL import Image, ImageDraw

from gun_skins import export, side_point


ICE = (222, 234, 230)
STEEL = (121, 138, 142)
INK = (33, 36, 41)
COAL = (49, 52, 56)
ORANGE = (244, 73, 11)
DEEP = (165, 42, 7)


def panels(pearl):
    """Side artwork projected at 32 samples per model unit. Barrel is finished separately."""
    image = Image.new("RGB", (896, 320), ICE)
    d = ImageDraw.Draw(image)

    def stripe(x, y, length, height, skew, color):
        d.polygon([(x, y), (x+length, y), (x+length+skew, y+height), (x+skew, y+height)], color)

    def diamond(x, y, r, color):
        d.polygon([(x-r, y), (x, y-r), (x+r, y), (x, y+r)], color)

    def ticks(x, y, count, color):
        for n in range(count):
            d.line((x+n*5, y, x+n*5, y+(6 if n % 3 == 0 else 3)), color, 2)

    def cross(x, y, r, width, color):
        d.line((x-r, y-r, x+r, y+r), color, width)
        d.line((x-r, y+r, x+r, y-r), color, width)

    if pearl:
        # The three X's span the handguard between the sight mount and magazine.
        for x in (151, 202, 253):
            cross(x, 104, 19, 12, INK)
        cross(103, 105, 15, 3, STEEL)
        cross(292, 105, 10, 2, STEEL)
        for y in (83, 127):
            d.line((23, y, 299, y), STEEL)
        d.line((43, 93, 76, 93, 76, 109, 43, 109), INK, 2)
        diamond(43, 101, 7, INK)
        diamond(43, 101, 4, ICE)
        ticks(49, 114, 8, INK)
        for i in range(6):
            x = 325+i*7
            d.rectangle((x, 73, x+4, 104), STEEL if i % 2 else INK)
        for x in (389, 417, 445):
            cross(x, 114, 8, 4, INK)
        ticks(364, 143, 14, INK)
        d.line((301, 125, 344, 125, 357, 136, 454, 136), INK, 2)
        d.line((490, 75, 490, 120, 520, 120), STEEL, 2)
        for k in range(3):
            stripe(535+k*9, 96, 4, 32, 11, INK)
        d.polygon([(638, 126), (736, 126), (742, 99), (839, 99), (839, 226), (638, 226)], INK)
        stripe(671, 114, 145, 12, 19, INK)
        for x in (680, 700, 720):
            cross(x, 108, 6, 3, INK)
        for x in (760, 795):
            diamond(x, 81, 7, INK)
        ticks(759, 141, 9, ICE)
        for index in range(7):
            stripe(766+index*6, 196, 2, 9, 3, ICE)
    else:
        d.polygon([(0, 93), (224, 93), (204, 131), (0, 131)], ORANGE)
        d.polygon([(0, 120), (212, 120), (259, 80), (307, 80), (307, 96),
                   (272, 96), (234, 135), (0, 135)], INK)
        for x in (42, 186):
            diamond(x, 107, 8, INK)
            diamond(x, 107, 5, ORANGE)
            diamond(x, 107, 2, INK)
        d.line((3, 87, 226, 87), STEEL, 2)
        ticks(245, 110, 8, INK)
        d.polygon([(346, 41), (470, 41), (416, 124), (376, 124), (413, 59), (346, 59)], ORANGE)
        stripe(399, 108, 54, 16, -10, ORANGE)
        stripe(373, 108, 14, 16, -10, ORANGE)
        stripe(469, 50, 23, 106, -59, ORANGE)
        d.polygon([(303, 132), (326, 132), (356, 163), (302, 163)], INK)
        d.line((561, 118, 578, 118, 596, 97, 622, 97), INK, 2)
        ticks(532, 72, 9, ORANGE)
        d.polygon([(677, 173), (786, 134), (806, 67), (855, 67), (855, 233), (677, 233)], ORANGE)
        d.polygon([(660, 136), (772, 136), (790, 95), (795, 95), (780, 146), (660, 146)], INK)
        for x in (736, 749):
            stripe(x, 117, 7, 13, 6, ORANGE)
        d.polygon([(768, 113), (779, 113), (773, 131), (758, 131)], INK)
        ticks(672, 102, 8, INK)
        ticks(787, 184, 5, INK)
    return image.load()


def painter(pearl):
    art = panels(pearl)

    def pixel(bone, cube, face, i, j, w, h, base):
        side = face in ("east", "west")
        u, v = (i+.5)/w, (j+.5)/h
        mat = cube.material
        z0 = cube.origin[2]
        z = z0 + cube.size[2]*(1-u if face == "east" else u if side else v)
        shade = {"up": 1.06, "down": .75, "north": .83, "south": .86}.get(face, 1.03 - .11*v)
        if bone == "att_sniper_scope" and mat != "glass":
            if -4.5 <= z0 <= -3:
                rgb = COAL if pearl else ORANGE
            elif z0 <= -9.9 or mat == "att_metal":
                rgb = INK
            elif -1 < z0 < 0:
                rgb = INK if pearl else ORANGE
            else:
                rgb = ICE
            if side:
                shade *= 1.14 - .3*v
                if min(i, w-i) < 3:
                    shade *= .7
        elif bone == "barrel":
            rgb = INK if mat == "aw_black" else ICE
            if mat == "flute" and abs(cube.size[0]) > .5:
                rgb = COAL
            if side:
                shade *= 1.13 - .35*v
        elif bone == "muzzle_default":
            rgb = STEEL if pearl and mat == "aw_black" else INK
        elif bone == "grip":
            rgb = INK
            if side:
                shade *= (.89, .92, 1.07, 1.02)[(i+j) % 4]
        elif bone == "magazine":
            rgb = INK if mat == "mag_steel" else COAL if pearl else ORANGE
            if side and mat == "mag_steel":
                shade *= (1.18, .77, 1, 1, 1, 1)[int(u*36) % 6]
        elif bone == "trigger" or bone == "bolt":
            rgb = INK if mat == "aw_black" else STEEL
        elif bone in ("stock", "receiver", "handguard"):
            if bone == "stock" and mat == "rubber":
                rgb = INK if pearl else ORANGE
            elif mat == "aw_black" and (bone != "receiver" or cube.origin[1] < 3 or cube.origin[1] == 4.25):
                rgb = INK
            else:
                rgb = art[side_point(cube, face, i, j, w, h)] if side else ICE
                if cube.pattern == "rails" and (i if side else j) % 13 < 2:
                    shade *= .7
        else:
            return None
        if min(i, w-i-1, j, h-j-1) == 0:
            shade *= 1.12 if j == 0 else .76
        if pearl and rgb == ICE:
            wave = sin(z*1.4 + v*1.8)
            rgb = (226+17*wave, 232-14*wave, 233+4*wave)
        return tuple(min(255, round(c*shade)) for c in rgb)

    return pixel


if __name__ == "__main__":
    export("awm", "asiimov", painter(False), scale=32)
    export("awm", "pearl", painter(True), scale=16)
