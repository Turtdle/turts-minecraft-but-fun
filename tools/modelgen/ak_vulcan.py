"""Vulcan AK-47 finish drawn by eye from the supplied rifle reference."""
from math import cos, sin
from PIL import Image, ImageDraw

from gun_skins import export, side_point


CARBON = (33, 34, 37)
SLATE = (60, 62, 66)
IVORY = (242, 238, 224)
ALLOY = (166, 167, 165)
BLUE = (95, 189, 233)
ICE = (156, 225, 255)


def graphics():
    """Projected onto the curved magazine and canted stock in side_point space."""
    art = Image.new("RGB", (896, 320), CARBON)
    draw = ImageDraw.Draw(art)

    def line(color, width, *pts):
        draw.line(pts, color, width, joint="curve")

    def panel(color, *pts):
        draw.polygon(pts, color)

    def screw(x,y):
        for dx,dy,r,c in [(0,1,5,ALLOY), (0,0,5,CARBON), (0,0,3,SLATE)]:
            draw.ellipse((x+dx-r,y+dy-r,x+dx+r,y+dy+r), c)
        line(CARBON, 2, (x-2,y+2), (x+2,y-2))

    # White dividing lines on a vented gas block and handguard.
    panel(IVORY,(199,25),(218,25),(230,56),(290,56),(307,46),
          (332,46),(367,28),(394,28),(394,130),(357,130),(329,91),
          (216,91),(209,101))
    line(ALLOY, 2, (211,72), (329,72), (365,109), (365,130))
    line(SLATE, 3, (218,83), (334,83), (365,115))
    for x in range(231,316,18):
        line(IVORY, 3, (x,28), (x+11,40))
    for x in range(222,333,16):
        line(ALLOY, 3, (x,126), (x+18,101))
        line(SLATE, 2, (x+5,126), (x+22,102))
    for x in (220,271,322):
        panel(CARBON, (x,73),(x+5,67),(x+33,67),(x+27,74))

    # Geometric receiver plating with cyan racing trim and a dark selector.
    panel(IVORY,(368,25),(413,25),(436,60),(628,60),(628,132),(590,132),
          (576,119),(555,119),(544,127),(452,127),(439,90),(368,90))
    panel(CARBON,(378,54),(425,54),(437,69),(419,69),(411,61),(378,61))
    panel(CARBON,(383,91),(423,91),(447,125),(384,125))
    panel(SLATE,(429,82),(486,82),(496,94),(471,110),(447,110))
    panel(CARBON,(436,86),(484,86),(487,93),(468,105),(451,105))
    panel(BLUE,(528,27),(568,27),(576,61),(537,61))
    panel(ICE,(572,30),(580,30),(588,61),(580,61))
    panel(SLATE,(588,34),(605,34),(617,58),(593,58))
    line(ALLOY, 2, (415,34), (439,66), (622,66))
    line(ALLOY, 1, (383,76), (432,76), (449,94))
    line(BLUE, 4, (466,117), (499,85), (588,85))
    line(CARBON, 2, (467,122), (501,90), (582,90))
    line(ALLOY, 2, (504,116), (587,116), (596,124))
    for x in range(506,580,5):
        line(CARBON, 2, (x,72), (x+3,76))
    for x in range(525,557,7):
        line(BLUE, 3, (x,107), (x+5,101))
    for pos in ((376,45),(405,48),(391,97),(430,76),(455,95),(494,97),
                (596,83),(612,115),(603,42)):
        screw(*pos)

    # The magazine bends around a centre roughly 8 blocks forward. Trace
    # the stripe through all five of its differently rotated steel sections.
    def arc(radius, start, end, steps=64):
        angles = (start+(end-start)*n/steps for n in range(steps+1))
        return [(round(170+radius*cos(t)),round(98+radius*sin(t))) for t in angles]

    for r,w,c in [(223,43,IVORY),(209,4,BLUE),(216,2,CARBON),(239,2,ALLOY),
                  (251,12,CARBON),(250,9,BLUE),(250,2,ICE)]:
        line(c,w,*arc(r,.14,.84))
    for n in range(12):
        t = .17+n*.06
        line(SLATE, 3, arc(212,t,t)[0], arc(229,t+.023,t+.023)[0])
        line(ALLOY, 2, arc(261,t,t)[0], arc(274,t+.025,t+.025)[0])
    panel(CARBON,(397,128),(434,128),(415,150),(402,145))
    line(BLUE, 4, (407,129), (414,139), (426,129))

    # Carbon buttstock with the paired blue slash wrapping round the heel.
    panel(SLATE,(686,80),(730,58),(780,69),(728,156),(698,151),(724,108))
    panel((44,45,49),(728,146),(784,71),(804,71),(762,156))
    line(CARBON, 2, (742,66), (741,153))
    panel(BLUE,(794,66),(820,66),(830,101),(781,166),(753,166),(805,99))
    panel(BLUE,(833,90),(839,109),(789,177),(780,167))
    panel(ICE,(842,103),(846,125),(810,178),(798,176))
    line(ICE, 3, (798,75), (805,99), (759,159))
    for i in range(5):
        line(ALLOY, 3, (844,94+18*i), (862,111+18*i))
    # Stacked grip grooves.
    for i in range(4):
        x,y = 528+6*i,149+17*i
        line(SLATE, 9, (x,y), (x+26,y-8), (x+30,y-16))
        line(ALLOY, 3, (x,y), (x+24,y-7), (x+29,y-15))
    return art


SIDE = graphics()


def pixel(bone,cube,face,i,j,w,h,base):
    if bone not in ("stock","receiver","grip","handguard","magazine_default"):
        return None
    if bone == "receiver" and (cube.origin[1] < 4 or cube.material in ("port","phosphate")):
        return None
    if bone == "magazine_default" and cube.material == "phosphate":
        return None
    if face in ("up", "down"):
        # Project the very edge of the side across the width of the stock.
        # The long stock cubes are pitched almost 180 degrees in the model.
        top = face == "up"
        x,y = side_point(cube, "west", j if top else h-1-j, 0 if top else 99, h, 100)
    else:
        x,y = side_point(cube,face,i,j,w,h)
    if face in ("east","west"):
        c = SIDE.getpixel((x,y))
    elif face in ("up","down") and bone == "stock" and cube.material == "ak_wood":
        c = SIDE.getpixel((x,y))
    elif bone == "magazine_default":
        c = IVORY if face == "down" else CARBON
    elif bone == "receiver" and cube.material != "ak_cover":
        c = IVORY if face == "up" else SLATE
    elif bone == "receiver" and face in ("up","down") and 528 < x < 574:
        c = BLUE
    else:
        c = CARBON
    grain = (i*29+j*37+i*j*3)%7-3
    if c == CARBON:
        # Woven grain on dark composite panels.
        grain += 5 if (x+y)%5 < 2 else 0
    return tuple(min(255,channel+grain) for channel in c)


if __name__ == "__main__":
    export("ak47","vulcan",pixel,scale=32)
