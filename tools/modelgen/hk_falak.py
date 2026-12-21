"""HK416 Falak. Ivory enamel with a scarlet and gold hooded serpent.

The receiver, port and magazine share a single engraved design in the gun's
unposed side plane. Rails, controls, grip and barrel retain exposed steel.
"""
from math import cos, sin, hypot, pi

from PIL import Image, ImageDraw

INK = "#442321"
BRONZE = "#96402a"
RUBY = "#a01717"
RED = "#d53826"
FLAME = "#ff7741"
GOLD = "#f8b94f"
CREAM = "#fff1d9"
PALE = "#fffcf1"
PEACH = "#edab73"
ATLAS_SCALE = 64
P = 144


def xy(z, y):
    return round((z+12)*P), round((8-y)*P)


def engraving():
    art = Image.new("RGB", (23*P, 11*P), CREAM)
    pen = ImageDraw.Draw(art)

    def line(color, width, *points):
        pen.line([xy(*p) for p in points], color, round(width*P), joint="curve")

    def plate(color, *points, edge=None):
        pen.polygon([xy(*p) for p in points], color, outline=edge, width=3)

    def coin(z, y, r, color):
        pen.ellipse([xy(z-r, y+r), xy(z+r, y-r)], fill=color)

    def wave(color, width, a, b, c, d):
        def point(t):
            return tuple(x*(1-t)**3+3*y*t*(1-t)**2+3*z*t*t*(1-t)+e*t**3
                         for x,y,z,e in zip(a,b,c,d))
        line(color,width,*(point(i/80) for i in range(81)))

    def coil(a, b, c, d, radius, taper=.65, shadow=RUBY):
        def sample(t, offset):
            s = 1-t
            x,y = (x*s**3+3*u*s*s*t+3*v*s*t*t+w*t**3 for x,u,v,w in zip(a,b,c,d))
            dx,dy = ((u-x)*s*s+2*(v-u)*s*t+(w-v)*t*t for x,u,v,w in zip(a,b,c,d))
            f = offset*radius*(1-t*(1-taper))/hypot(dx,dy)
            return x-dy*f, y+dx*f

        for i,color in ((1,INK),(.92,RED),(.8,shadow),(.58,FLAME),(.17,GOLD)):
            outer = [sample(t/96,i) for t in range(97)]
            inner = [sample(t/96,-i) for t in range(96,-1,-1)]
            plate(color,*outer,*inner)
        for off,color in ((-.85,GOLD),(.83,BRONZE),(.7,GOLD),(-.4,CREAM)):
            line(color,.025,*(sample(j/80,off) for j in range(81)))
        # Staggered rows of inset cloisonne scales along a curved spine.
        for row in range(6):
            for j in range(19):
                t = .025 + (j+.5*(row%2))*.049
                o = (row-2.5)*.25
                edge = [sample(t-.013,o-.145),sample(t+.013,o-.11),
                        sample(t+.023,o),sample(t+.014,o+.12),sample(t-.013,o+.145)]
                line(BRONZE,.018,*edge)
                line(PALE if row in (2,3) else GOLD,.017,*edge[1:3])

    # Fine rising-sun engraving behind the neck and upper scrollwork.
    for i in range(96):
        ang = i*pi/48
        line("#f7d5aa",.018,(-1,4),(-1+6*cos(ang),4+6*sin(ang)))
    for z in (-3.65,-2.55,-1.35,.25,1.2):
        for j in range(8):
            x,y = z+.2*sin(j),4.15+j*.38
            coin(x,y,.045,PEACH)
            coin(x,y,.025,CREAM)

    # Gold cartouches on the forward handguard, below a narrow ivory rail.
    plate(INK,(-11,7),(-4,7),(-4,4.25),(-11,4.25))
    for margin,color in ((0,BRONZE),(.035,GOLD),(.085,RUBY),(.12,PALE)):
        left,right = -10.58+margin,-4.53-margin
        top,bottom = 6.42-margin,4.6+margin
        plate(color,(left,top-.28),(left+.22,top),(right-.22,top),(right,top-.28),
              (right,bottom+.24),(right-.19,bottom),(left+.19,bottom),(left,bottom+.24))
    for n in range(8):
        x = -10.25+n*.704
        for offset, shade in ((0,PEACH),(.045,BRONZE),(.082,GOLD),(.135,PALE)):
            line(shade,.024,(x+offset,4.83),(x+.32+offset,6.21))
        for sign in (-1,1):
            y = 5.53
            line(RED,.032,(x+.46,y),(x+.29,y+sign*.29),(x+.47,y+sign*.52),
                 (x+.55,y+sign*.25),(x+.44,y+sign*.18))
        coin(x+.43,5.52,.075,GOLD)
        coin(x+.43,5.52,.035,RED)
    for y in (4.87,6.15):
        line(PEACH,.028,(-10.22,y),(-4.92,y))

    # Magazine fluting and curved red-gold lower bands.
    plate(CREAM,(-4,2),(-2,2),(-2,-2),(-4,-2))
    for z in (-3.95,-3.8,-3.27,-3.18,-2.3,-2.08):
        line(PEACH,.032,(z,2),(z,-2))
        line(PALE,.065,(z+.052,2),(z+.052,-2))
    for n in range(14):
        y = -1.72+n*.07
        wave(RED if n%3==0 else PEACH,.021,(-4,y),(-3.3,y+.21),(-2.4,y-.24),(-2,y))
    line(INK,.08,(-4,-1.95),(-2,-1.95))
    line(RED,.05,(-4,-1.88),(-2,-1.88))
    coil((-2.14,2.8),(-2.64,1.52),(-3.1,-.15),(-2.05,-.6),.61,.07)
    coil((-.5,3.95),(.6,4.82),(1.16,4.75),(1.96,5.14),.44,.25)
    # Recurved hood and a distinctly pale ventral side.
    coil((-2.21,2.05),(-.35,3.34),(-.42,5.04),(-1.12,5.88),.73,1)
    plate(RED,(-3.59,5.76),(-2.76,6.38),(-2.07,6.63),(-1.22,6.53),
          (-.33,6.28),(.67,5.87),(1.8,5.64),(1.05,5.53),(-.14,5.47),
          (-1.59,5.62),(-2.24,5.48),(-3.03,5.05),edge=INK)
    coil((-3.35,5.42),(-1.94,7.55),(-.48,5.54),(1.77,5.66),.53,.09)
    for n in range(5):
        wave(GOLD,.017,(-3.45,5.57),(-2.65,7.38-n*.095),(-.92,6.65-n*.1),(.46,6.05-n*.08))
    # Cream mask, dark eye sockets, gemstone eye and open fangs.
    plate(CREAM,(-3.62,5.31),(-3.16,5.76),(-2.82,5.56),(-2.26,5.55),
          (-1.78,5.14),(-1.46,4.54),(-1.61,4.04),(-2.1,3.73),(-2.47,3.43),
          (-3.25,2.64),(-3.67,2.79),(-3.6,3.74),(-3.29,4.4),(-3.6,4.93),edge=INK)
    plate(INK,(-3.32,4.55),(-3.03,4.81),(-2.68,4.6),(-2.27,4.45),
          (-1.94,4.6),(-2.19,4.11),(-2.63,3.95),(-3.34,3.02),(-3.52,3.2))
    plate(RUBY,(-3.27,4.34),(-2.8,4.2),(-2.41,4.22),(-2.79,3.86),(-3.33,3.23))
    line(FLAME,.06,(-3.25,4.19),(-3.07,3.99),(-3.35,3.33))
    for x,y in ((-3.26,4.71),(-2.54,4.47)):
        plate(PALE,(x-.08,y),(x+.18,y-.015),(x+.15,y-.4),(x-.07,y-.71),edge=BRONZE)
    plate(BRONZE,(-3.35,5.38),(-3.03,5.54),(-2.26,5.22),(-2.5,4.86),
          (-2.99,4.99),(-3.19,4.8),(-3.37,5.0))
    plate(INK,(-3.13,5.44),(-2.42,5.21),(-2.55,4.96),(-2.78,5.04))
    coin(-2.73,5.17,.144,RED)
    coin(-2.73,5.17,.085,GOLD)
    line(INK,.047,(-2.71,5.26),(-2.75,5.09))
    coin(-2.68,5.23,.035,PALE)
    plate(INK,(-3.56,5.27),(-3.38,5.24),(-3.43,5.04))
    for n in range(6):
        z,y = -1.76-n*.21,4.49-n*.264
        line(BRONZE,.033,(z-.15,y+.25),(z+.04,y+.18),(z+.17,y-.07),(z,y-.26))
        line(PEACH,.043,(z-.18,y+.16),(z+.04,y+.09),(z+.09,y-.1))
    wave(RED,.046,(-3.14,3.78),(-3.5,3.21),(-2.89,2.82),(-3.41,2.55))
    line(RUBY,.035,(-3.22,2.79),(-3.23,2.42))

    # Narrow coils over the butt, framed with dark stepped end panels.
    plate(INK,(5,6.5),(9.5,6.5),(9.5,2.5),(5,2.5))
    plate(CREAM,(5,6.5),(9.36,6.5),(9.36,4.6),(6.06,4.6),(6.2,5.01),(6.02,5.6))
    for d in (0,.06,.12,.18,.24,.30):
        wave(PEACH,.018,(6,4.74+d),(7.18,5.05+d),(8.4,4.68+d),(9.38,4.83+d))
    coil((6.07,4.68),(7.08,5.44),(5.13,6.45),(7.24,6.22),.18,.83)
    coil((7.18,6.22),(9.54,5.95),(9.75,4.43),(8.14,4.97),.15,.08)
    for n in range(9):
        coin(7.1+n*.17,5.75-n*.045,.037,PEACH)
    plate(PALE,(7.12,4.3),(7.68,4.3),(9.28,2.73),(8.57,2.73))
    line(RUBY,.064,(7.65,4.32),(9.35,2.68))
    coin(8.92,3.93,.19,GOLD)
    coin(8.92,3.93,.15,INK)
    coin(8.91,3.98,.08,PALE)
    return art.resize((23*64,11*64),Image.Resampling.LANCZOS)


ART = engraving().load()


def pixel(bone, cube, face, i, j, w, h, base):
    x0,y0,z0 = cube.origin
    sx,sy,sz = cube.size
    if bone not in ("receiver", "bolt", "handguard", "magazine_default", "stock_default",
                    "grip", "barrel", "muzzle_default"):
        return None
    u,v = (i+.5)/w,(j+.5)/h
    side = face in ("east","west")
    z = z0 + sz*(u if face=="west" else 1-u if side else v if face=="up" else
                  1-v if face=="down" else float(face=="south"))
    y = y0 + sy*(1 if face=="up" else 0 if face=="down" else 1-v)
    if bone in ("barrel","muzzle_default") or (bone=="stock_default" and z0 < 5):
        if any(abs(z-a)<.062 for a in (-14.47,-14.31,-12.54,-11.8,4.52)):
            return 176,43,18
        return None
    if bone == "grip":
        if y < .24:
            return (218,62,24) if y>.09 else (85,22,14)
        if side and .17 < u < .84 and .12 < v < .91:
            n = 20 if ((i+j)%9 < 2 or (i-j)%9 < 2) else 0
            return 47+n,42+n,41+n
        return None
    if bone=="handguard":
        if cube.material=="phosphate" or y0<4:
            return None
        if y0==6.5:
            if face=="up":
                return None
            return (255,237,199) if y>6.66 else (64,49,39)
    if bone=="receiver" and y0==2 and sy==1:
        return None
    if bone=="stock_default" and cube.material=="rubber":
        if z0==9.5 and .10<u<.24 and side:
            return 138,31,16
        return None
    if not side:
        if (face=="up" and bone=="receiver") or (bone=="stock_default" and y<4.5):
            return None
        if face=="down":
            return 68,37,28
        if face in ("north","south") and bone!="magazine_default":
            return None
        if .1<u<.12 or .88<u<.9:
            return 187,83,43
        return 244,217,176
    color = ART[int((z+12)*64),int((8-y)*64)]
    grain = ((i*73+j*137+3*i*j)%13)-6
    return tuple(min(255,max(c+grain,0)) for c in color)


if __name__ == "__main__":
    from gun_skins import export
    export("hk416","falak",pixel,scale=ATLAS_SCALE)

