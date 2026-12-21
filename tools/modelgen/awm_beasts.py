"""Two AWM finishes, drawn by eye from Turt's supplied views.

Coordinates follow the rifle's z/y axes. Run this script from modelgen to
regenerate the two 2048 atlases and their matching icon assets.
"""
from math import hypot, sin
from random import Random

from PIL import Image, ImageDraw

from gun_skins import export


SCALE = 32


def xy(z, y):
    return round((17+z)*SCALE), round((7-y)*SCALE)


def spline(points):
    """Catmull-Rom samples with near-uniform spacing for scales and fire."""
    knots = [points[0], *points, points[-1]]
    for a,b,c,d in zip(knots,knots[1:],knots[2:],knots[3:]):
        n = max(2, int(hypot(c[0]-b[0], c[1]-b[1])*SCALE))
        for i in range(n):
            t = i/n
            yield tuple(q + .5*t*((r-p) + t*((2*p-5*q+4*r-s) + t*(3*(q-r)+s-p)))
                        for p,q,r,s in zip(a,b,c,d))
    yield points[-1]


class Drawing:
    def __init__(self):
        self.canvas = Image.new("RGBA", (29*SCALE,8*SCALE))
        self.draw = ImageDraw.Draw(self.canvas)
        self.rng = Random(101)

    def poly(self, color, *points):
        self.draw.polygon([xy(*p) for p in points], color)

    def line(self, color, width, *points):
        self.draw.line([xy(*p) for p in points], color, width, joint="curve")

    def dot(self, color, z, y, radius):
        self.draw.ellipse((xy(z-radius,y+radius),xy(z+radius,y-radius)), color)


def atheris():
    a = Drawing()
    ink, blue, teal = "#071625", "#174c77", "#107777"
    jade, lime, light = "#29d880", "#a6f461", "#c8fff3"

    def coil(points, width):
        path = list(spline(points))
        for color, ratio in [(ink,1.08),(blue,1),(teal,.75)]:
            a.line(color, round(width*SCALE*ratio), *path)
        # Individual keeled diamonds wrap the spine in staggered rows. Change
        # their orientation on each bend, then catch light on one leading edge.
        for i in range(len(path)-5,4,-9):
            z,y = path[i]
            u,v = path[i+4][0]-path[i-4][0], path[i+4][1]-path[i-4][1]
            length = hypot(u,v)
            u,v = u/length, v/length
            for j in range(-2,3):
                def p(x,h):
                    x = 1.5*x + .14*(j%2)
                    h = (j+h)*width*.186
                    return z+x*u-h*v, y+x*v+h*u
                stripe = sin(i*.12+j*.83)
                body = (teal, jade, lime) if stripe > 0 else (blue,teal,jade)
                if j < -1:
                    body = (blue,"#277fba","#7cd4fa")
                if j == 2:
                    body = (ink,teal,jade)
                a.poly(ink,p(-.12,0),p(.025,-1),p(.15,0),p(.025,1))
                a.poly(body[0],p(-.08,0),p(.025,-.78),p(.14,0),p(.025,.78))
                a.poly(body[1],p(.01,0),p(.03,.8),p(.14,0))
                a.line(body[2],1,p(-.08,0),p(.025,.83),p(.14,0))
                if a.rng.random() < .25:
                    a.line(light,1,p(.016,.1),p(.07,.04))

    coil([(-9.1,4.95),(-7.4,4.28),(-6.48,4.6),(-5.38,5.55),
          (-4.37,5.44),(-3.85,4.12),(-2.96,3.66),(-1.9,4.06),
          (-.5,5.39),(.57,5.54),(1.47,4.54),(3.2,4.46),(4.84,4.27),
          (6.85,4.29),(7.91,4.1),(8.66,3.25),(9.48,1.93),
          (9.17,1.03),(7.98,.94),(7.07,1.27),(5.64,.76),(4.42,1.22)], 1.13)
    coil([(.75,4.58),(.52,3.11),(1.48,2.41),(1.28,1.41),(.18,.49)], .78)
    coil([(8.01,4.26),(8.33,3.18),(9.56,2.61),(9.67,1.38)], .72)
    # Forked crimson tongue, open mouth and curved fangs.
    a.line("#9b183c", 3, *spline([(-11.84,4.46),(-12.81,4.16),(-13.97,4.36),(-14.95,4.08)]))
    a.line("#ed3455", 1, (-14.91,4.09),(-15.39,4.13),(-16.02,4.43))
    a.line("#ed3455", 1, (-14.91,4.09),(-15.54,3.93),(-15.95,4.04))
    a.poly(ink,(-12.99,4.56),(-11.32,5.04),(-9.35,4.63),(-10.21,4.16),
           (-12.19,3.92),(-12.67,4.09),(-11.27,4.39))
    a.poly("#872d57",(-12.73,4.48),(-10.55,4.61),(-11.15,4.29))
    a.line("#77cade", 3,(-12.57,4.05),(-11.56,4.13),(-10.08,4.47))
    for x,h in ((-12.61,.42),(-12.33,.28),(-11.8,.16),(-11.52,.15)):
        a.poly(light,(x,4.58),(x+.03,4.46),(x+.16,4.58-h),(x+.17,4.58))
    # Wedge-shaped head with a row of shields along the lip.
    a.poly(ink,(-13.05,4.52),(-12.94,4.93),(-12.46,5.17),(-11.55,5.33),
           (-10.04,5.36),(-8.37,5.06),(-8.12,4.57),(-9.05,4.35),
           (-10.31,4.27),(-11.74,4.61))
    a.poly(teal,(-12.99,4.6),(-12.83,4.9),(-12.19,5.11),(-11.42,5.26),
           (-9.96,5.27),(-8.56,5.01),(-9.28,4.4),(-10.5,4.44),(-11.84,4.7))
    for i in range(16):
        x = -12.84 + .257*i
        y = 4.6+.12*sin(i*.4)
        a.poly(light if i%3 else jade, (x,y),(x+.04,y+.12),(x+.26,y+.22),(x+.21,y+.03))
        if i > 7:
            a.poly(blue,(x,y+.28),(x+.68,y+.52),(x+.31,y+.14))
            a.line(lime,2,(x+.02,y+.28),(x+.68,y+.52))
    a.line(jade,3,(-12.87,4.96),(-11.59,5.21),(-10.04,5.26),(-9.24,5.12))
    a.line(lime,1,(-12.39,5.11),(-11.5,5.28),(-10.13,5.29))
    a.dot(ink,-12.46,4.93,.078)
    a.dot(ink,-11.71,4.89,.08)
    a.dot(ink,-11.16,4.94,.267)
    a.dot(lime,-11.16,4.94,.202)
    a.poly(ink,(-11.16,5.14),(-11.06,4.94),(-11.16,4.73),(-11.23,4.94))
    a.dot("#ffffff",-11.24,5.03,.046)
    a.line(teal,3,(-11.63,5.29),(-11.32,5.14),(-10.48,5.29))
    return a.canvas


def wildfire():
    # Project a wind-swept flame field across the action, grip and thumbhole.
    # Follow the hot centre of each plume, then bend the cooler tongues further
    # downwind. The same coordinates on adjacent parts keep the fire continuous.
    import numpy as np

    a = Drawing()
    rng = np.random.default_rng(2397)
    width, height = a.canvas.size
    y, z = np.mgrid[:height,:width].astype('f')/SCALE
    y, z = 7-y, z-17

    def eddies(u,v):
        grid = rng.standard_normal((256,256))
        i,j = np.floor(u).astype(int),np.floor(v).astype(int)
        x,t = u-i,v-j
        x,t = x*x*(3-2*x),t*t*(3-2*t)
        return ((grid[j,i]*(1-x)+grid[j,i+1]*x)*(1-t)
               +(grid[j+1,i]*(1-x)+grid[j+1,i+1]*x)*t)

    u = z-.45*y+.47*np.sin(2*y+z*.69)
    v = y-.2*np.sin(z*2.5+y)
    turbulence = .23*eddies(u*1.4,v*2)+.125*eddies(u*3,v*3)+.06*eddies(u*6,v*7)
    wisps = .19*eddies(u*2.6,(v+turbulence)*5)+.084*eddies(z*6,y*8)
    x = z + turbulence*.69 + wisps*.27
    h = y + turbulence*.46 + wisps*.25
    heat = np.zeros_like(z)

    def plume(*knots):
        for (ax,ay,ar),(bx,by,br) in zip(knots,knots[1:]):
            dx,dy = bx-ax,by-ay
            t = np.clip(((x-ax)*dx+(h-ay)*dy)/(dx*dx+dy*dy),0,1)
            d = np.hypot(x-ax-t*dx,h-ay-t*dy)
            radius = np.maximum(.035,ar+t*(br-ar))
            np.maximum(heat, np.exp(-(d/radius)**1.5)*np.minimum(1,2.35*radius),out=heat)

    # Rising flame on the receiver. Forks taper toward the rail.
    plume((-5,1.0,.12),(-4.4,2.35,.57),(-4.15,3.55,.81),(-4.53,4.7,.59),
          (-4.12,5.44,.44),(-2.95,5.98,.03))
    plume((-4.6,2.1,.34),(-5.22,3.6,.52),(-5.1,4.79,.34),(-5.55,5.68,0))
    plume((-4.0,3.3,.50),(-3.34,4.22,.42),(-3.54,5.05,.16),(-2.69,5.57,0))
    plume((-4.13,3.46,.51),(-3.3,2.77,.50),(-2.85,1.83,.39),(-1.67,1.18,.04))
    plume((-4.35,5.07,.43),(-2.16,5.28,.24),(-1.04,4.97,0))
    # A broad sweep through the thumbhole, then one last high arch at the butt.
    plume((.28,.22,.19),(.8,1.7,.69),(1.18,3.87,.75),(2.08,4.8,.65),
          (3.13,4.52,.56),(4.97,3.63,.45),(6.26,4.12,.51),(7.48,5.06,.74),
          (8.48,4.49,.5),(9.15,2.91,.45),(9.95,1.4,.11))
    plume((.88,2.86,.56),(.43,4.28,.34),(-.13,4.92,0))
    plume((1.16,3.94,.46),(1.72,5.68,.35),(2.65,6.44,0))
    plume((6.35,4.1,.35),(7.41,4.23,.49),(8.16,3.46,.42),(8.71,2.34,.12))
    plume((7.7,5.02,.31),(8,5.71,.24),(9.08,6.12,0))
    plume((8.96,2.9,.33),(9.47,4.16,.34),(9.32,5.38,0))
    plume((4.0,.65,.13),(5.35,1.31,.37),(6.56,.97,.41),(7.46,1.19,.47),
          (8.02,1.84,.25),(8.96,1.87,0))
    heat = heat * (1+wisps*.96+turbulence*.52+.065*rng.standard_normal(z.shape))
    ramp = [(0,(48,25,25)),(.08,(99,22,23)),(.24,(190,30,5)),(.47,(247,65,7)),
            (.64,(255,133,0)),(.85,(255,194,8)),(1.10,(255,233,49)),(1.37,(255,248,158))]
    rgb = [np.interp(heat,[k for k,_ in ramp],[c[i] for _,c in ramp]) for i in range(3)]
    a.canvas = Image.fromarray(np.dstack([*rgb,255*(heat>.025)]).astype('uint8'))
    a.draw = ImageDraw.Draw(a.canvas)
    ash, coal, red, fire = "#240f13", "#74191a", "#ca2410", "#ff4815"
    # Embers scatter across the charcoal fore-end.
    for _ in range(140):
        z,y = a.rng.uniform(-16.35,-6.45),a.rng.uniform(4.04,5.35)
        a.line(a.rng.choice((coal,coal,red,fire)),1,(z,y),(z-.11,y+.025))
    a.poly(red,(-16.18,4.35),(-15.93,4.92),(-15.64,5.22),
           (-15.61,4.88),(-15.27,5.04),(-15.54,4.45))
    a.poly(ash,(-16.02,4.45),(-15.66,4.91),(-15.72,4.65),(-15.45,4.67))
    return a.canvas


def paint(drawing, green):
    bright = (71,246,146) if green else (236,60,44)
    accent = (43,115,181) if green else (154,40,34)
    dark = (28,42,52) if green else (35,33,35)
    def pixel(bone,cube,face,i,j,w,h,base):
        if bone.startswith("att_") and bone not in ("att_sniper_scope","att_bipod"):
            return None
        _, y0, z0 = cube.origin
        _, sy, sz = cube.size
        u,v = (i+.5)/w,(j+.5)/h
        side = face in ("east","west")
        z = z0+sz*(u if face == "west" else 1-u if side else
                   v if face == "up" else 1-v if face == "down" else float(face=="south"))
        y = y0+sy*(1 if face=="up" else 0 if face=="down" else 1-v)
        fleck = (i*37+j*61+i*j*7)%9-4
        if bone == "att_sniper_scope":
            if cube.material == "glass":
                return None
            if z < -9.85 or z > 1.84 or y > 8.84:
                return bright
            if min(abs(z-zr) for zr in (-9.72,-7.51,-4.42,-3.08,-.98,.92)) < .061:
                return accent
            if z0 in (-4.5,-4.25) and face in ("east","west") and .38 < hypot(u-.5,v-.5) < .47:
                return accent
        elif bone == "muzzle_default":
            if cube.material == "flute":
                return None
            return bright if z < -24.86 or z > -23.68 else accent
        elif bone in ("barrel","trigger","att_bipod"):
            return accent if abs(z+23.11)<.09 or bone=="att_bipod" and z<-18 else None
        elif bone == "stock" and z0 >= 10:
            return accent if z < 10.15 else None
        elif side and y < 6.51:
            art = drawing.getpixel(xy(z,y))
            if art[3]:
                return art[:3]
        if bone in ("bolt","receiver","magazine","stock") and cube.material == "aw_black":
            if cube.origin[0] < -1 or cube.origin[0] > 0:
                return accent if .34 < hypot(u-.5,v-.5) < .47 else None
        if face == "down":
            fleck -= 12
        elif face == "up":
            fleck += 14
        if green and (bone=="att_sniper_scope" or cube.material=="aw_green"):
            if (i+j)%8==0 or (i-j)%8==0:
                fleck += 9
        if not green and bone != "att_sniper_scope" and z > -6.4:
            fleck += 6*sin(y*3+z*2) + 3*sin(y*7-z*2)
            dark_red = 23 if bone in ("receiver", "stock") and y < 5.5 else 12
            return (dark[0]+dark_red+round(fleck),dark[1]+round(fleck*.55),dark[2]+round(fleck*.55))
        return tuple(max(0,c+round(fleck)) for c in dark)
    return pixel


if __name__ == "__main__":
    export("awm","wildfire",paint(wildfire(),False),scale=SCALE)
    export("awm","atheris",paint(atheris(),True),scale=SCALE)
