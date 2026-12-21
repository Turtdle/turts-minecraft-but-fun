"""Colt Anaconda Fade, Amber Fade and Blaze, plus Desert Eagle Blaze.

    python tools/modelgen/anaconda_fades.py
"""
from math import exp, sin

from PIL import Image, ImageDraw

from gun_skins import curve, export, side_axes


FINISHES = {
    "fade": ((143, 155, 164), (166, 143, 113), (189, 119, 53), (209, 125, 43),
             (184, 78, 34), (170, 34, 55), (144, 21, 72), (97, 25, 72)),
    "amber_fade": ((130, 151, 167), (102, 135, 134), (62, 110, 95), (83, 112, 67),
                   (124, 128, 57), (138, 87, 47), (172, 86, 38), (187, 106, 54)),
}
LACQUER = (33, 36, 43)


def flames():
    """Swept ribbons taper through vermilion into glossy black on the cylinder."""
    canvas = Image.new("RGB", (640, 320), LACQUER)
    d = ImageDraw.Draw(canvas)
    tongues = [
            (71, 57, 209, -61, 22), (90, 30, 130, 51, 20),
            (89, 100, 171, -38, 21), (133, 87, 191, 38, 28),
            (105, 157, 240, -48, 31), (179, 126, 169, 38, 25),
            (110, 186, 185, 56, 32), (259, 67, 165, 1, 18),
            (267, 188, 126, -64, 25), (206, 206, 142, -27, 24),
            (268, 269, 114, 5, 19), (20, 8, 145, 49, 17)]
    for x, y, length, lift, width in reversed(tongues):
        def point(t, offset):
            return x+t*length, y+lift*t+offset*width

        for t, size, color in ((1, 1.0, "#721b15"), (.89, .78, "#a72512"),
                               (.72, .53, "#e73809"), (.52, .30, "#fc6d08")):
            top = curve(point(-.3, 0), point(t*.31, -1.3-size), point(t*.58, 2-size), point(t, 0))
            bottom = curve(point(t, 0), point(t*.54, 2+size*.5), point(t*.36, -1.15+size), point(-.3, 0))
            d.polygon(top + bottom, color)
    for j in range(320):
        length = round(120+14*sin(j*.055)+22*sin(j*.108))
        for i in range(length+65):
            factor = max(0, (i-length)/65)**.65
            d.point((i, j), tuple(round(a+(b-a)*factor)
                                  for a, b in zip((236, 132, 13), canvas.getpixel((i, j)))))
    return canvas.load()


def fade_color(stops, z, y):
    # The upper rear catches the warm end of the fade, leaving the lower front cool.
    t = min(1, max(0, .105*(z+6.8) + .157*(y-5) + .04)) * (len(stops)-1)
    index = min(len(stops)-2, int(t))
    a = t-index
    return tuple((1-a)*c + a*n for c, n in zip(stops[index], stops[index+1]))


def grip(face, i, j, w, h):
    """Satin gray stippled rubber, inset screw and a polished rim."""
    u, v = (i+.5)/w, (j+.5)/h
    edge = min(i, j, w-i-1, h-j-1)
    grain = ((i*31+j*43+i*j*17) % 37)-18
    k = 68 + 34*(u-.5)**2 + grain*.64 + 13*(1-v)
    if edge < 5:
        k *= .6 if edge < 2 else 1.26
    if face in ("east", "west") and h >= 1.25*w:
        dx, dy = i-w//2, j-h//4
        r = dx**2 + dy**2
        if r < 140:
            k = 32 if r > 100 or abs(dx+dy) < 2 else 167 if dy < 0 else 116
        if edge > 9 and r > 260:
            k += (i+j) % 5 * 3-9
    return int(k), int(k*.989), int(k*.967)


def painter(name, deagle=False):
    flame = flames() if name == "blaze" else None

    def pixel(bone, cube, face, i, j, w, h, base):
        if cube.material == "de_grip":
            level = 21 + ((i+j) % 7)*2 if (i-j) % 7 else 15
            if min(i, j, w-i-1, h-j-1) < 4:
                level = 47
            return level, level, level+2
        if bone == "grip" and not deagle:
            return grip(face, i, j, w, h)
        if cube.material not in ("an_barrel", "an_frame", "an_cyl", "an_flute", "an_parts",
                                 "de_frame", "de_slide", "de_flute", "de_barrel", "de_inner",
                                 "bright_steel", "de_mag"):
            return None
        u, v = (i+.5)/w, (j+.5)/h
        side = face in ("east", "west")
        if side:
            x, a, dx, dy, tx, ty = side_axes(cube.origin, cube.size, cube.pivot, cube.rotation,
                                            face == "east")
            z, y = (x+u*dx+v*tx)/32-16, 8-(a+u*dy+v*ty)/32
        else:
            _, oy, oz = cube.origin
            _, sy, sz = cube.size
            z = oz+sz*(v if face == "up" else 1-v if face == "down" else int(face == "south"))
            y = oy+sy*(1-v if face in ("north", "south") else int(face == "up"))
        if bone in ("latch", "ejector"):
            rgb = (131, 129, 122)
        elif deagle:
            if bone == "grip" or cube.material in ("bright_steel", "de_mag"):
                rgb = LACQUER
            else:
                rgb = flame[int((z+5.55)*74), int((6.3-y)*72)]
        elif flame is not None:
            rgb = flame[int((z+7)*64), int((6.95-y)*64)]
        else:
            rgb = fade_color(FINISHES[name], z, y)

        # Two studio strips, a soft horizon and cut-metal edge glints.
        shade = {"up": 1.16, "down": .54, "north": .77, "south": .75}.get(face, .81)
        grain = ((i*71+j*37+i*j*7) % 19)-9
        reflect = 0
        if side:
            shade += .28*sin((v+.09)*5.4) + .14*v
            reflect = 108*exp(-((v-.09)/.035)**2)+42*exp(-((v-.84)/.07)**2)
            reflect += 73*exp(-((z+y*.65-1.84)/.43)**2)
        if cube.material in ("an_flute", "de_flute"):
            shade *= .62
            reflect *= .38
        if cube.material == "de_slide" and cube.size[0] > 2:
            shade *= (.59, .71, .84, 1, 1.34, 1.71, 1.33, 1, .9, .85)[i % 10]
            reflect *= .45
        edge = min(i, j, w-i-1, h-j-1)
        if edge == 0:
            shade *= .52
            reflect *= .22
        elif edge < 4:
            reflect += 44 if j < h//2 else 18
        return tuple(max(0, min(255, round(c*shade + reflect + grain*.35))) for c in rgb)

    return pixel


if __name__ == "__main__":
    export("deagle", "blaze", painter("blaze", True), scale=64)
    for skin in ("fade", "amber_fade", "blaze"):
        export("anaconda", skin, painter(skin), scale=64)
