"""Aristocrat, Bladestorm and Minima. Hand-plotted for the Colt Anaconda.

The barrel side panels use (z, y) coordinates in the supplied model. The
cylinder uses its own local coordinates, so the engraving turns with it.
"""
from math import cos, exp, hypot, pi, sin

from PIL import Image, ImageDraw

from gun_skins import export


SCALE = 64


def xy(z, y):
    return round((z+7)*SCALE), round((7-y)*SCALE)


def shade(c, amount):
    n = round(amount)
    return tuple(max(0, min(255, channel+n)) for channel in c)


class Engraving:
    def __init__(self):
        self.sheet = Image.new("RGBA", (10*SCALE,6*SCALE))
        self.brush = ImageDraw.Draw(self.sheet)

    def stripe(self, colors, widths, points):
        path = [xy(*p) for p in points]
        for c,w in zip(colors,widths):
            self.brush.line(path, c, w, joint="curve")

    def screw(self, x, y, gold=False):
        for c,r in (("#15161a",.088),("#edc06c" if gold else "#a9bdc4",.071),("#2a3337",.044)):
            self.brush.ellipse((xy(x-r,y+r),xy(x+r,y-r)),c)
        self.stripe(["#060807"],[1],[(x-.036,y-.036),(x+.036,y+.036)])


def aristocrat():
    a = Engraving()
    gold = ("#231b16","#88501d","#fce49d","#d1933e","#ffedac")
    for pts in [
            [(-6.72,4.34),(-5.04,4.34),(-4.6,4.39),(-4.11,4.55),(-3.44,4.96),(-2.71,5.01)],
            [(-4.97,4.34),(-4.37,4.38),(-3.77,4.35),(-2.79,4.31),(-2.42,4.11)],
            [(-2.46,4.04),(-3.04,4.36),(-3.82,4.98),(-3.86,5.12),(-3.69,5.27),
             (-3.34,5.34),(-2.83,5.83),(-2.66,5.9),(-.68,5.9),(-.57,5.79),
             (-.57,4.27),(-.68,4.14),(-2.1,4.14)],
            [(-.54,5.69),(-.22,5.41),(.12,5.28),(.28,5.06),(.24,4.88),(-.55,4.75)],
            [(-3.58,5.13),(-2.42,5.13),(-2.42,4.78),(-3.29,4.78)]]:
        a.stripe(gold, (14,11,8,5,2), pts)
    a.stripe(gold,(10,8,6,3,1),[(-6.69,4.27),(-6.69,5.9)])
    for x,y in ((-.46,6.08),(.43,4.55),(-1.82,3.77)):
        a.screw(x,y,True)
    return a.sheet


def bladestorm():
    a = Engraving()
    # Inlaid spirals with polished bevels, turning in alternating directions.
    silver = ("#152c35","#56676c","#f5f3ec","#abaea8")
    def spiral(x,y,r,angle,turn,width):
        # Sweep both sides as a single ribbon so tiny tapered parts share
        # one bevel instead of leaving breaks between short line segments.
        for color,extra in zip(silver,(5,3,1,-2)):
            inner,outer = [],[]
            for n in range(121):
                t = n/120
                f = r*(1-.97*t)
                theta = angle+t*turn*pi*2.64
                h = max(.5,width*(1-.93*t)**.62+extra)/(2*SCALE)
                inner.append(xy(x+(f-h)*cos(theta),y+(f-h)*sin(theta)))
                outer.append(xy(x+(f+h)*cos(theta),y+(f+h)*sin(theta)))
            a.brush.polygon(outer+inner[::-1],color)
    for x,y,r,angle,turn,w in [
            (-6.29,4.93,.65,2.6,-1,10),(-5.64,5.33,.38,1.4,1,8),
            (-4.89,4.89,.86,3.21,-1,14),(-4.23,5.4,.24,.82,1,9),
            (-3.59,5.5,.58,3.73,1,13),(-2.96,4.56,.51,2.75,-1,11),
            (-.24,4.81,.63,1.06,-1,10),(.63,4.3,.54,2.97,-1,9)]:
        spiral(x,y,r,angle,turn,w)
    for pts in [
            [(-6.74,5.83),(-6.35,5.86),(-6.05,5.8),(-5.84,5.56),(-5.7,5.09)],
            [(-5.6,4.28),(-5.68,4.69),(-5.59,5.17),(-5.32,5.53),(-4.96,5.69)],
            [(-4.22,4.27),(-4.18,4.79),(-3.96,5.23),(-3.67,5.51)],
            [(-3.42,4.89),(-3.09,5.26),(-2.77,5.44),(-2.38,5.36)],
            [(-3.25,4.5),(-2.86,4.43),(-2.51,4.14),(-1.53,4.11),(-.77,4.26)],
            [(-.7,5.57),(-.22,5.29),(.29,5.21),(.74,4.9),(1.08,4.5)]]:
        a.stripe(silver,(12,10,8,6),pts)
    a.screw(-.56,5.96)
    a.screw(.91,4.53)
    return a.sheet


def minima():
    a = Engraving()
    for pts in [
            [(-6.68,5.83),(-5.71,5.83),(-5.34,5.12),(-4.01,5.12),(-3.22,5.4)],
            [(-4.89,5.37),(-4.49,5.37),(-3.86,5.73),(-2.51,5.06),(-2.3,5.06)],
            [(-4.13,5.49),(-3.91,5.62)],[(-3.61,5.12),(-3.22,5.33)],
            [(-6.57,4.99),(-2.73,4.99),(-2.73,4.41),(-6.57,4.41)],
            [(-1.66,4.24),(-1.11,4.04),(-.53,4.04)],
            [(-.7,5.65),(-.35,5.52),(.28,5.03),(.58,5.03)]]:
        a.stripe(("#756f6d","#292829"),(3,2),pts)
    a.stripe(("#252427","#faf8ee"),(7,3),[(-5.75,5.9),(-5.39,5.09)])
    a.stripe(("#1e1d20","#999590"),(10,3),[(-3.56,4.84),(-2.76,4.84)])
    return a.sheet


def handle(style, z, y):
    if style == "aristocrat":
        x,t = z-.95, y-2.93
        d = hypot(x,t)
        if d < .215 or abs(x) < .055 and abs(t)<.345:
            if .142 < d < .182:
                return (60,36,21)
            if d < .088:
                return (65,55,42)
            return (240,195,101) if t>0 else (174,114,44)
        if y < 1.87:
            return (210,150,64)
        curve = (abs(x/.7)**4 + abs(t/.88)**4)**.25
        relief = 0
        if curve < 1:
            groove = min((x*4+t*3.2)%1, (x*4-t*3.2)%1)
            relief = -29 if groove < .09 else 14 if groove < .19 else 0
        elif curve < 1.046:
            relief = -36
        elif curve < 1.083:
            relief = 19
        return shade((215,196,174),relief-29*x*x+10*sin(6*y))
    if style == "bladestorm":
        shine = 45*exp(-((y-3.96)*6)**2)
        if .64<z<1.67 and 2.14<y<3.45:
            shine += 14*sin((y-2.14)*pi*9)
        return shade((26,31,44),shine+5*cos(z*5))
    mark = 12 if (z<.52 or z>1.39) and (2.02<y<2.06 or 3.78<y<3.82) else 0
    return shade((55,53,54),mark+6*sin(z*4))


def cylinder(style, mat, u, v):
    # Outer faces of six overlapping, rotated billets form the 12 facets.
    # The alternating flutes are separate parts on top of them.
    if style == "aristocrat":
        band = min(abs(u-.14), abs(u-.2), abs(u-.94))
        if mat=="an_flute":
            band = min(abs(v-.09),abs(v-.91),abs(u-.08))
        elif mat=="an_cyl":
            band = min(band, abs(abs(v-.5)-.48*(1-u)**2))
        if band < .024:
            return (243,204,123)
        return shade((49,47,51),19*cos((v-.5)*pi))
    if style == "bladestorm":
        if mat=="an_flute":
            d = hypot(max(0,u-.76)*3.6, (v-.5)*2)
            return (133,128,121) if d<.76 else (244,240,221) if d<.88 else (87,81,77)
        return shade((150,146,140),55*sin(pi*v)-36*u)
    if mat=="an_flute" and .49<u<.88 and abs(v-.5)<.094:
        return (252,250,244)
    return shade((53,50,50),18*sin(pi*v))


def finish(style):
    art = {"aristocrat":aristocrat, "bladestorm":bladestorm, "minima":minima}[style]()
    def pixel(bone,cube,face,i,j,w,h,base):
        if bone not in ("receiver","crane","grip","barrel","latch","hammer","trigger","cylinder"):
            return None
        if cube.material in ("an_dark","red"):
            return None
        u,v = (i+.5)/w,(j+.5)/h
        side = face in ("east","west")
        if bone == "cylinder":
            if side and cube.material=="an_flute":
                return cylinder(style,cube.material,1-u if face=="east" else u,v)
            if face in ("up","down"):
                return cylinder(style,cube.material,v if face=="up" else 1-v,u)
            return None
        _, y0, z0 = cube.origin
        _, sy, sz = cube.size
        z = z0+sz*(u if face=="west" else 1-u if side else v if face=="up" else
                   1-v if face=="down" else float(face=="south"))
        y = y0+sy*(1 if face=="up" else 0 if face=="down" else 1-v)
        grain = (i*19 + j*53 + i*j*11)%7-3
        if bone=="grip":
            return shade(handle(style,z,y),grain if side else -29)
        if side:
            r,g,b,a = art.getpixel(xy(z,y))
            if a:
                return (r,g,b)
        shine = 24 if face=="up" else -19 if face=="down" else 0
        if side:
            shine += 16 if j<2 else -13 if j==h-1 else 0
        if style=="aristocrat":
            if bone in ("hammer","latch","trigger") or y<4.23 or y>6.12 or z< -6.66:
                return shade((206,154,72),shine+27*cos(13*y))
            shine += 34*exp(-((y-5.7)*3.4)**2) - 22*exp(-((y-4.98)*8)**2)
            color = (57,51,47)
        elif style=="bladestorm":
            shine += 65*exp(-((y-5.83)*6)**2) - 23*exp(-((y-4.83)*4)**2)
            color = (58,98,111) if y<6.1 else (112,177,199)
        else:
            color = (82,78,76) if y>=5.04 else (57,54,53)
            if y<5.04 and z< -2.76 and y < 4.33 - (z+2.76)*.168:
                shine -= 15
        return shade(color,grain+shine)
    return pixel


if __name__ == "__main__":
    for name in ("aristocrat","bladestorm","minima"):
        export("anaconda",name,finish(name),scale=SCALE)
