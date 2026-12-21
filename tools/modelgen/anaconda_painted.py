"""Sakura, Crazy 8, and Tango on the stock Colt Anaconda.

Paint a continuous profile in the coordinates of the existing frame.
The grip artwork follows its local rake. The fluted cylinder has its own
rotating pattern sampled across the twelve facets in the resting pose.
"""
from math import sin, cos, pi, hypot, radians
from random import Random
from PIL import Image, ImageDraw

SCALE = 64
P = 4*SCALE


class Panel:
    def __init__(self, color):
        self.art = Image.new("RGB",(10*P,7*P),color)
        self.pen = ImageDraw.Draw(self.art)

    @staticmethod
    def xy(x,y):
        return round((x+7)*P), round((7-y)*P)

    def disk(self,x,y,r,color):
        self.pen.ellipse([self.xy(x-r,y+r),self.xy(x+r,y-r)],color)

    def shape(self,color,*pts):
        self.pen.polygon([self.xy(*p) for p in pts],color)

    def stroke(self,color,w,*pts):
        self.pen.line([self.xy(*p) for p in pts],color,round(P*w),joint="curve")

    def curl(self,color,w,x,y,r,phase,direction=1):
        self.stroke(color,w,*[(x+r*t*cos(phase+t*9.7*direction),y+r*t*sin(phase+t*9.7*direction))
                              for t in (i/70 for i in range(71))])

    def finish(self):
        return self.art.resize((10*SCALE,7*SCALE),Image.Resampling.LANCZOS).load()


def sakura():
    p = Panel("#e1dfdd")
    rng = Random(43443)
    for y,w,c in ((6.19,.035,"#fffbf6"),(5.86,.03,"#fbf6f0"),(4.47,.042,"#b7b7b7"),
                  (4.37,.05,"#f9faf9"),(4.26,.06,"#95979b")):
        p.stroke(c,w,(-6.75,y),(-2.75,y))
    # Horizon in mist and a low, red sun. Cut occasional gaps in the disc.
    for j in range(194):
        t = (j-96)/96
        x = .48 * max(0,1-t*t)**.5
        c = (240,round(109-t*57),round(90-t*37))
        y = 5.49+.37*t
        p.stroke(c,.007,(-4.32-x,y),(-4.32+x,y))
    for z,y,w in ((-4.16,5.74,.53),(-3.87,5.66,.35),(-5,5.48,.66)):
        p.shape("#f1e9e5",(z,y),(z+w,y+.018),(z+w*.9,y+.033))
    # Distant foothills, main peak and snow lines.
    for x,y,size,c in ((-4.94,5.49,.42,"#a4a4a4"),(-4.5,5.45,.41,"#9b9a9b"),
                        (-3.29,5.4,.63,"#a4a4a4"),(-3.86,5.66,.84,"#575b60")):
        p.shape(c,(x-size,5.05),(x-size*.68,5.21),(x-.19,y-.11),
                (x,y),(x+.11,y-.03),(x+.4*size,5.25),(x+size,5.05))
        for _ in range(60):
            off = rng.uniform(-1,1)
            u = x+size*off*.61
            p.shape("#ededeb" if rng.random()<.54 else "#999395",
                    (x+off*.12,y-.05),(u,5.1+abs(off)*.13),(u+rng.random()*.025,5.14))
        p.shape("#fcf5ec",(x-.16,y-.12),(x,y),(x+.11,y-.03),(x+.18,y-.16),
                (x+.06,y-.09),(x+.04,y-.18),(x-.03,y-.08))
    for n in range(90):
        x,y = rng.uniform(-5.35,-2.82),rng.uniform(4.95,5.15)
        p.stroke("#d7d2cf",.009,(x,y),(x+.34,y+.006))

    def flower(x,y,r):
        p.disk(x,y,r*.39,"#de5775")
        for i in range(5):
            a = i*2*pi/5+.51
            for da in (-.18,.18):
                p.disk(x+r*.63*cos(a+da),y+r*.63*sin(a+da),r*.313,"#ec7998")
                p.disk(x+r*.67*cos(a+da),y+r*.67*sin(a+da),r*.22,"#ffc8d4")
            p.stroke("#cd4569",.008,(x,y),(x+r*.52*cos(a),y+r*.52*sin(a)))
        p.disk(x,y,r*.17,"#ffe3a8")

    for x,y,dx,dy in ((-6.84,5.61,1.79,-.43),(-6.73,5.56,.97,-.97),
                      (-6.7,5.77,1.2,.21),(-.66,6.2,.33,-.71),(.12,5.31,1.11,-1.1)):
        for n in range(12):
            t = n/12
            z,h = x+dx*t,y+dy*t+.115*sin(t*6)
            p.stroke("#45454c",.056-.046*t,(z,h),(z+dx/12,h+dy/12+.115*(sin(t*6+.5)-sin(t*6))))
            if rng.random()>.65:
                continue
            z2,h2 = z+rng.uniform(-.12,.16),h+rng.uniform(-.22,.22)
            p.stroke("#575459",.013,(z,h),(z2,h2))
            flower(z2,h2,rng.uniform(.058,.129))
    for n in range(106):
        x = rng.uniform(-6.71,.66)
        y = rng.uniform(4.31,6.31)
        if -5<x<-3 and y>5:
            continue
        r = rng.uniform(.012,.042)
        p.shape(rng.choice(("#ed93a8","#f5b2c0","#e97796")),(x-r,y),(x+r,y+r),(x,y-r))
    # Delicate cartouche on polished cylinder.
    p.shape("#eeeeef",(-2.22,4.21),(-.8,4.21),(-.8,5.78),(-2.22,5.78))
    for i in range(4):
        p.stroke("#464351",.014,*[(-2.12+j*.011,4.53+.053*i+.85*(j/108)**2)
                                   for j in range(110)])
    for x,y,r in ((-1.86,4.89,.15),(-1.58,4.75,.14),(-1.48,5.22,.17),(-1.26,5.22,.095)):
        p.curl("#353642",.017,x,y,r,3.1)
    return p.finish()


def crazy():
    p = Panel("#202229")
    rng = Random(3243)
    # Overlapping scraps of violet lacquer, torn into triangles at the edges.
    for row in range(20):
        x = -6.82+.255*row
        for j in range(10):
            y = 3.74+j*.26
            t = (x+6.82)/4.75
            s = rng.random()
            if t>.51 and y>4.56 and s<t*.97:
                continue
            c = (round(119-79*t+58*s),round(43-25*t+29*s),round(245-168*t+80*s*(1-t)))
            p.shape(c,(x,y),(x+.4,y+.42),(x+.52,y+.17),(x+.53,y-.12))
    p.shape("#202229",(-3.97,6.16),(-3.26,5.93),(-2.58,5.94),(-2.21,4.04),
            (-.04,4.14),(-.07,6.42),(-3.81,6.46))
    p.shape("#272237",(-6.84,5.55),(-4.72,5.08),(-2.85,5.1),
            (-2.963,4.73),(-4.84,4.96),(-6.83,5.16))
    p.shape("#483a74",(-6.75,4.92),(-5.45,4.72),(-3.72,4.45),(-6.67,4.36))
    p.shape("#3f384d",(-6.01,5.82),(-4.56,5.84),(-2.82,5.52),(-3.12,5.18),(-4.61,5.37))
    p.stroke("#c9add6",.024,(-6.72,4.36),(-5.18,4.53),(-3.81,4.35))
    for x,y in ((-4.94,5.63),(-3.46,5.48)):
        p.stroke("#15181b",.07,(x-.16,y+.16),(x+.17,y-.16))
        p.stroke("#15181b",.049,(x-.14,y-.14),(x+.12,y+.19))
    p.disk(-4.25,5.62,.156,"#8c8980")
    p.disk(-4.3,5.59,.038,"#262433")
    p.disk(-4.19,5.59,.038,"#262433")
    p.stroke("#252426",.05,(-4.33,5.49),(-4.18,5.49))
    # Eight-ball badge on the wood grip with a worn double outline.
    for y,r in ((3.49,.59),(2.3,.72)):
        for shade,scale in (("#eeeacb",1.15),("#4a3936",1.04),("#241e23",1),
                            ("#e2dcc1",.63),("#413f3f",.46),("#262429",.39)):
            p.disk(.96,y,r*scale,shade)
    return p.finish()


def tango():
    p = Panel("#1c2631")
    rng = Random(516)
    def rose(x,y,r):
        p.disk(x,y,r,"#170f13")
        # Scalloped petals lean around the flower, giving the outer edge a ragged silhouette.
        for ring in range(4,0,-1):
            count = 3+ring
            for n in range(count):
                a = 2*pi*n/count+ring*1.95
                d = 3.51/count
                def at(angle,radius):
                    return x+r*radius*cos(angle),y+r*radius*sin(angle)
                q = ring*.245
                edge = [at(a-d,q*.71),at(a-d*.66,q*.97),at(a-d*.16,q*.92),
                        at(a+d*.24,q*1.03),at(a+d*.81,q*.9),at(a+d,q*.63)]
                p.shape("#52131a",*edge,at(a,q*.52))
                p.shape("#922023",*edge,at(a,q*.72))
                p.stroke("#e55038",.02,*edge[:4])
                p.stroke("#2d1018",.014,*edge[3:])
        p.curl("#ff7354",.016,x,y,r*.23,3.2)
    def leaf(x,y,a):
        dx,dy = .21*cos(a),.21*sin(a)
        p.shape("#3e652f",(x,y),(x+dx*.73+dy*.29,y+dy*.73-dx*.29),
                (x+dx,y+dy),(x+dx*.5-dy*.26,y+dy*.5+dx*.26))
        p.stroke("#91a451",.012,(x,y),(x+dx,y+dy))
    for x,y,dx,dy in ((-6.75,5.38,4.32,.04),(-6.72,4.53,4.32,.4),(-3.15,4,3.82,.21),
                      (-2.91,6,2.46,.1),(-.62,5.93,1.13,-1.46)):
        chain = [(x+dx*t/96,y+dy*t/96+.132*sin(t*.18)) for t in range(97)]
        p.stroke("#557a39",.025,*chain)
        for j,(z,h) in enumerate(chain[::5]):
            leaf(z,h,rng.uniform(.28,2.1)*(-1)**j)
    for x,y,r in ((-5.45,4.91,.36),(-4.13,5.46,.429),(-2.52,4.72,.347),
                  (-.48,4.39,.285),(.36,4.73,.38)):
        rose(x,y,r)
    # Deep relief on the walnut grip.
    p.shape('#b26d40',(-.12,1.23),(2,1.23),(2,3.52),(-.12,3.52))
    for i in range(9):
        x,y = .33+i*.16,1.88+i*.125
        for side in (-1,1):
            z,h = x+.11*side,y-.21*side
            p.curl("#63301c",.068,z,h,.198,i*.7,side)
            p.curl("#ffce88",.032,z+.004,h+.029,.198,i*.7,side)
    return p.finish()


def painter(skin):
    art = {"sakura":sakura,"crazy_8":crazy,"tango":tango}[skin]()
    sak = skin=="sakura"
    eight = skin=="crazy_8"
    metal = (215,213,210) if sak else (34,33,37) if eight else (35,45,51)
    def pixel(bone,cube,face,i,j,w,h,base):
        if bone not in ("receiver","barrel","crane","cylinder","grip","hammer","trigger","latch"):
            return None
        if cube.material in ("an_dark","red"):
            return None
        x0,y0,z0 = cube.origin
        sx,sy,sz = cube.size
        u,v = (i+.5)/w,(j+.5)/h
        side = face in ("east","west")
        z = z0+sz*(u if face=="west" else 1-u if side else v if face=="up" else
                   1-v if face=="down" else float(face=="south"))
        y = y0+sy*(1 if face=="up" else 0 if face=="down" else 1-v)
        noise = ((i*31+j*17+i*j*13)%13)-6
        def shade(color,delta):
            return tuple(min(255,max(0,round(c+delta))) for c in color)

        if bone=="grip":
            if sak:
                # Seigaiha waves stagger by half a tile on every row.
                for row in range(0,2):
                    yy = (y% .27)+row*.27
                    zz = (z+.5*(int(y/.27)-row)*.57)%.57-.285
                    radius = hypot(yy,zz)
                    if radius<.341:
                        return shade((52,50,53) if radius%.066<.019 else (78,76,80),noise)
                return 45,45,48
            grain = 9*sin(z*53+1.8*sin(y*3))+4*sin(153*z+.3*sin(y*13))+noise
            color = (63,52,49) if eight else (178,109,64)
            if side:
                motif = art[int((z+7)*SCALE),int((7-y)*SCALE)]
                if (eight and motif!=(32,34,41)) or (not eight and y<3.27 and motif!=(28,38,49)):
                    color = motif
            return shade(color,grain)

        if bone=="cylinder":
            if face in ("north","south"):
                return (92,91,91) if sak else (35,35,37)
            a = radians(cube.rotation[2])
            x = x0+sx*(float(face=="east") if side else u)
            y = 5+sin(a)*x+cos(a)*(y-5)
            if sak:
                col = art[int((z+7)*SCALE),int((7-y)*SCALE)]
                return shade(col,(-166 if y<4.59 else -94 if y>5.49 else -41 if y>5.39 else 0)+noise*.37)
            if eight and -2.05<z<-1.04:
                if abs((y-4.85)%.3-.15)<.134 and .02<(z-abs(((y-4.85)%.3)-.15))%.303<.087:
                    return shade((171,165,148),noise)
            return shade((44,47,50) if eight else (26,35,43),
                         (43 if y>5.55 else -15 if y<4.72 else 0)+noise)

        if bone in ("hammer","trigger","latch"):
            if not sak and not eight:
                return shade((170,132,82),noise+(26 if v<.22 else 0))
            return None
        if not side:
            return shade(metal,16 if face=="up" else -18)
        col = art[int((z+7)*SCALE),int((7-y)*SCALE)] if y>=3.82 else metal
        if bone=="barrel" and y0<5.9:
            if v<.035:
                return shade(col,35)
            if v>.96:
                return shade(col,-28)
            if not sak and not eight and y<4.51:
                return shade((118,93,66),noise)
        if eight and noise==6 and ((j*i+3*i)%13)==3:
            return 141,125,117
        return shade(col,noise*.6)
    return pixel


if __name__ == "__main__":
    from gun_skins import export
    for name in ("sakura","crazy_8","tango"):
        export("anaconda",name,painter(name),scale=SCALE)

