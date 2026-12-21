"""Golden AK-47 and Desert Eagle. Regenerate with python tools/modelgen/golden.py."""
from gun_skins import export


# Dark cuts in the metal, reflected amber, yellow highlights and bright polished edges.
GOLD = ((70, 34, 16), (112, 55, 16), (148, 78, 15), (178, 98, 15), (205, 127, 20),
        (226, 149, 24), (244, 174, 27), (255, 198, 44), (255, 216, 75),
        (255, 230, 125), (255, 242, 168), (255, 251, 213))
BLACK = ((20, 16, 19), (32, 27, 27), (44, 37, 34), (55, 47, 41), (69, 60, 50))
METAL = {"de_barrel", "de_slide", "de_frame", "de_flute", "ak_cover", "ak_steel",
         "ak_wood", "ak_wood_dark", "mag_steel", "barrel_steel"}


def grip(i, j, w, h, side):
    """Two scales of knurling around a four-point gold inset."""
    depth = min(i, w - 1 - i, j, h - 1 - j)
    if depth == 0:
        return GOLD[7 if j < h // 2 else 4]
    if depth <= 2:
        return BLACK[depth - 1]
    if side and h >= w:
        x, y = abs(i - w // 2) * 32 // w, abs(j - h // 2) * 32 // w
        r = max(x, y) + min(x, y) // 2
        if r < 9:
            if r in (7, 8):
                return GOLD[9 if j < h // 2 else 4]
            if 2 * min(x, y) + max(x, y) < 6:
                return GOLD[10 if i <= w // 2 else 6]
            return BLACK[0]
    return BLACK[(i + j) % 4] if (i - j) % 4 else BLACK[0]


def pixel(bone, cube, face, i, j, w, h, base):
    material = cube.material
    side = face in ("west", "east")
    if bone == "grip" and material in ("ak_wood_dark", "de_grip"):
        return grip(i, j, w, h, side)
    if material == "bolt_steel" or (material == "bright_steel" and bone == "slide"):
        return GOLD[4 if face == "down" else 9 if j < h * .35 else 7 if j < h * .6 else 5]
    if material == "phosphate" and bone == "receiver" and side and w >= 60:
        return GOLD[8] if min(i, w - i, j, h - j) == 3 else BLACK[(j // 4) % 4]
    if bone.startswith("att_") or material not in METAL:
        return None

    # Share the same oblique streaks of reflected light across adjacent parts.
    _, oy, oz = cube.origin
    sx, sy, sz = cube.size
    u = (i + .5) / w
    v = (j + .5) / h
    z = oz + sz * (1 - u if face == "east" else u if face == "west" else
                   v if face == "up" else 1 - v if face == "down" else int(face == "south"))
    y = oy + sy * (1 if face == "up" else 0 if face == "down" else 1 - v)
    reflection = (z + y * .48) % 5.55
    light = (3 if reflection < .26 else 2 if reflection < .88 else 1 if reflection < 1.32
             else -2 if 3.43 < reflection < 4.19 else -1 if reflection > 2.5 else 0)
    level = (8, 8, 7, 6, 6, 5, 4, 4, 5, 6, 5, 3)[int(v * 12)]
    if face == "up":
        level = 8 if i > w // 3 else 9
    if face == "down":
        level = 2
    if face in ("north", "south"):
        level -= 2
    if material in ("ak_cover", "de_slide"):
        level += 1
    if material in ("barrel_steel", "ak_wood_dark"):
        level -= 1
    level += light

    # Long chased lines on the furniture, with a stepped lozenge at each end.
    d = min(i, w - 1 - i)
    border = min(j, h - 1 - j)
    if side and material in ("ak_wood", "ak_wood_dark") and w >= 48 and h >= 24:
        cut = abs(j - h // 2)
        if min(d, border) == 3:
            return GOLD[2]
        if 5 <= d <= 19 and abs(d - 12) + cut in (3, 6, 7):
            return GOLD[1 if cut < 6 else 10]
        if d > 18 and cut in (0, 1):
            return GOLD[3 + 7 * cut]
    if side and material == "ak_steel" and sz >= 7:
        # Fine stepped sun-ray frieze below the selector.
        if min(d, h - 1 - j) == 4:
            return GOLD[2]
        if d > 5 and abs(i % 12 - 6) + h - j == 12:
            return GOLD[3]
        if j == h - 8 and i % 12 == 6:
            return GOLD[1]
    if side and material == "mag_steel":
        # Three continuous stamped ribs on the curved magazine.
        # These cubes are rotated by about a quarter turn on their side.
        channel = int(j*32/h) % 8
        if h // 4 <= j < h - h // 4 + 3:
            level += (-4, -2, 2, 1, 0, 0, 0, 0)[channel]
    if side and material == "de_slide" and sx > 2:
        level = (2, 3, 8, 7, 7)[((i - j // 4) // 2) % 5]
    if side and material == "de_flute":
        # A paired laurel engraving along the barrel.
        y = abs(j - h // 2)
        if min(d, border) < 3:
            return GOLD[7 if j < h // 2 else 2]
        level = 3 if j < h // 2 else 5
        if d in (4, 5) or (d < 51 and y < 2):
            return GOLD[10]
        if d >= 6 and y >= 3:
            blade = abs((d + y // 2) % 10 - 5)
            if blade + abs(y - 7) * .5 <= 3:
                return GOLD[9 if y < 8 else 7]
    if material != "mag_steel" or not side:
        if j == 0:
            level = 10 + light
        elif j == h - 1:
            level = 1
        elif d == 0:
            level = 4
        elif d == 1:
            level += 2
    return GOLD[max(0, min(11, level))]


if __name__ == "__main__":
    for name in ("ak47", "deagle"):
        export(name, "golden", pixel, scale=16 if name == "ak47" else 32)
