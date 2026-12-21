"""AK-47 Crane Flight. Run python tools/modelgen/ak_crane_flight.py."""
from math import sin
from random import Random

from PIL import Image, ImageDraw

from gun_skins import curve, export, side_point


INK = "#322e27"
SILK = "#f8f4e9"
OCHRE = "#ac7c38"


def mountain(d, rng, x, y, size, color):
    """Layer brush-stroked cliffs and a line of distant pines."""
    ridge = []
    for i in range(-size, size):
        t = abs(i)/size
        p = (x+i, round(y+t*size*.58 + sin(i*.28)*1.8 + rng.uniform(-2, 2)))
        ridge.append(p)
        if i % 3 == 0:
            d.line([p, (x+i+rng.randint(1, 7), p[1]+rng.randint(1, 5))], color)
        if i % 7 == 3 and t > .49:
            h = rng.randint(2, 9)
            d.line([p, (p[0], p[1]-h)], color)
            for k in range(1, h):
                w = k // 3
                d.line((p[0]-w, p[1]-h+k, p[0]+w, p[1]-h+k), color)
    d.line(ridge, color)


def crane(d):
    # Arcing ink feathers, painted into the receiver and magazine as one illustration.
    for i in range(18):
        start = (456 + i, 105 + i*.33)
        tip = (492 + i*11, 36 + i*i*.23)
        top = curve(start, (480, 74+i), (510+i*5, 78-i), tip)
        bottom = curve(tip, (500+i*5, 79-i), (495, 92+i), start)
        d.polygon(top + bottom, SILK, "#8a867c")
        d.line(top[8:23], "#63615f")
        d.line(top[-6:], INK)
    for i in range(7):
        tip = (309+i*11, 269+i*3)
        upper = curve((473-i*3, 106), (416, 155+i), (390+i, 213), tip)
        lower = curve(tip, (418+i, 214), (425+i*3, 162), (473-i*3, 106))
        d.polygon(upper + lower, SILK, "#aca899")
        d.line(upper[22:], INK, 2)
    # S-shaped neck with a lacquer-red crown, dark cheek and long tapered bill.
    neck = curve((494, 108), (412, 142), (506, 81), (445, 80))
    d.line(neck, INK, 19, joint="curve")
    d.line(neck, SILK, 13, joint="curve")
    d.line([(x+3, y+1) for x, y in neck], "#c4bfb2", 3, joint="curve")
    d.polygon([(433, 80), (384, 89), (438, 89)], INK)
    d.line((431, 84, 397, 88), OCHRE, 2)
    d.ellipse((428, 69, 461, 91), SILK, INK, 2)
    d.polygon([(426, 77), (434, 70), (446, 67), (459, 71), (451, 77)], "#c32818", "#7b180d")
    d.line((431, 81, 450, 79, 459, 82, 467, 88), INK, 6, joint="curve")
    d.ellipse((435, 77, 443, 85), "#e9ac45", INK)
    d.ellipse((438, 79, 441, 82), INK)
    d.point((438, 79), SILK)


def artwork():
    canvas = Image.new("RGB", (896, 352), "#e7dfcf")
    d = ImageDraw.Draw(canvas)
    rng = Random(927)
    for i in range(13):
        mountain(d, rng, 180+i*34, rng.randrange(52, 87), rng.randint(34, 74), "#b6b2a6")
    for x, y, r in [(211, 79, 43), (249, 69, 34), (291, 93, 49), (343, 77, 36),
                    (365, 105, 48), (388, 86, 48), (579, 85, 54), (618, 61, 66),
                    (382, 176, 38), (337, 223, 42), (342, 250, 60)]:
        mountain(d, rng, x, y, r, "#656158")
    for y in (108, 112, 119, 154, 167, 189, 260):
        for _ in range(7):
            x = rng.randint(192, 588)
            d.line((x, y, x+rng.randint(7, 53), y), "#c1b39a")
    crane(d)
    d.rectangle((623, 0, 895, 220), "#77716c")
    for start, width, color in [(52, 2, OCHRE), (63, 3, "#4f483e"), (68, 1, INK),
                                (77, 4, OCHRE), (85, 2, "#dac094"), (91, 1, INK)]:
        d.line(curve((598, start), (775, start+28), (694, 195), (864, 188)),
               color, width, joint="curve")
    d.line(curve((647, 70), (713, 29), (769, 112), (866, 83)), OCHRE, 3)
    d.line(curve((616, 69), (713, 14), (769, 107), (866, 77)), "#f1cd89", 1)
    d.ellipse((777, 97, 821, 141), "#a62017", "#6f190d")
    for i in range(18):
        x, y = rng.randint(639, 819), rng.randint(83, 133)
        if (x-799)**2 + (y-119)**2 < 560:
            continue
        d.line(((x-3, y-2), (x, y), (x+3, y-1)), INK)
    return canvas.load()


def painter():
    art = artwork()

    def pixel(bone, cube, face, i, j, w, h, base):
        if bone.startswith(("att_", "side_mount_", "flash_")) or cube.material == "port":
            return None
        side = face in ("west", "east")
        v = (j+.5)/h
        level = {"up": 1.08, "down": .71, "north": .83, "south": .91}.get(face, 1.)
        grain = ((17*i + 37*j + 73*i*j) % 31 - 15) * .0028
        gold = (bone in ("front_sight", "muzzle_default", "rear_sight", "charging_handle")
                or bone in ("handguard", "barrel") and cube.material in ("ak_steel", "butt_steel")
                or bone == "receiver" and cube.material in ("phosphate", "bolt_steel"))
        if gold:
            rgb = (190, 126, 39)
            level *= (1.34, 1.27, 1, .72, .55, .74, .82, .56)[int(v*8)]
            if min(i, j, w-i-1, h-j-1) == 2:
                rgb = (252, 219, 149)
        elif bone in ("grip", "barrel", "trigger") or cube.material in ("ak_wood_dark", "butt_steel"):
            rgb = (75, 71, 66)
            level *= 1.32 - v*.68
            if bone == "grip":
                level *= (.79, .9, 1, 1.17)[(i+j) % 4]
            if bone == "handguard" and j in (2, 3, h-3):
                rgb = (186, 140, 74)
        else:
            rgb = art[side_point(cube, face, i, j, w, h)] if side else (
                (114, 108, 99) if bone == "stock" else (234, 225, 209))
            if side:
                level *= 1.02 - .12*v
            if bone == "magazine_default":
                if side:
                    level *= (.51, .68, .94, 1.05, 1.04, 1, 1, .98)[int(j*32/h) % 8]
                if face == "north" or j == h-2:
                    rgb = (122, 101, 68)
        if j == 0:
            level += .19
        if i in (0, w-1) or j == h-1:
            level *= .8
        return tuple(min(255, round(c*(level+grain))) for c in rgb)

    return pixel


if __name__ == "__main__":
    export("ak47", "crane_flight", painter(), scale=32)
