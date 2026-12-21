"""Silver dragon inlay for the Desert Eagle. Turt's supplied reference, drawn on the model axes."""
from math import sin, cos, pi, hypot
from random import Random

from PIL import Image,ImageDraw
from gun_skins import export

SCALE=96
S=4
INK=8
SILVER=213
WHITE=248

class Etching:
    def __init__(self,w,h):
        self.mask=Image.new("L",(w*S,h*S))
        self.pen=ImageDraw.Draw(self.mask)

    def line(self,pts,w=1.6,c=SILVER):
        self.pen.line([(round(x*S),round(y*S)) for x,y in pts],c,width=max(1,round(w*S*1.18)),joint="curve")

    def shape(self,*pts,c=SILVER):
        self.pen.polygon([(round(x*S),round(y*S)) for x,y in pts],c)

    def stroke(self,p,*curves,w=1.7,c=SILVER):
        pts=[p]
        for a,b,d in zip(*[iter(curves)]*3):
            for n in range(1,41):
                t=n/40
                pts.append(tuple((1-t)**3*j+3*(1-t)**2*t*k+3*(1-t)*t*t*l+t**3*m
                                 for j,k,l,m in zip(p,a,b,d)))
            p=d
        self.line(pts,w,c)

    def body(self,path,r,spacing):
        # Sample by length so a tight turn does not pinch the scales together.
        rows=[]
        last=None
        for i in range(1501):
            u=i/1500
            x,y=path(u)
            if last and hypot(x-last[0],y-last[1])<spacing: continue
            x1,y1=path(u+.0001)
            angle=complex(x1-x,y1-y)
            rows.append((complex(x,y),angle/abs(angle),r(u)))
            last=x,y
        def p(j,s,t):
            mid,axis,radius=rows[j]
            a=mid+axis*complex(s*spacing,t*radius)
            return a.real,a.imag
        for j in range(1,len(rows)):
            self.shape(p(j-1,0,-1),p(j-1,0,1),p(j,0,1),p(j,0,-1),c=INK)
        for side in [-1,1,.72]:
            self.line([p(j,0,side) for j in range(len(rows))],2 if side!=.72 else 1.25)
        for j in range(len(rows)):
            for col in range(-3,3):
                a=col*.27
                b=(col%2)*.5
                self.line([p(j,b,a-.12),p(j,b+.46,a),p(j,b+.57,a+.14),
                           p(j,b+.42,a+.25),p(j,b,a+.34)],1.22,190)
            self.line([p(j,0,.72),p(j,-.34,1)],1.25,180)
            if j%2==1:
                self.shape(p(j,0,-1),p(j,.55,-1.22),p(j,1,-1),c=WHITE)

    def ready(self):
        return self.mask.resize((self.mask.width//2,self.mask.height//2),Image.Resampling.LANCZOS).load()


def serpent():
    a=Etching(800,150)
    a.body(lambda t:(71+160*t,168-197*t+23*sin(2*pi*t)),lambda t:39-9*t,10)
    a.body(lambda t:(344+520*t,35-66*cos(t*pi*2.7-2.74)+6*sin(t*16)),lambda t:49-15*t,10)
    # Curling smoke and a foreclaw around the muzzle.
    for i in range(3):
        x,y=46+52*i,86-13*i
        a.stroke((x+46,-6),(x+46,39),(x-5,49),(x+4,y),
                 (x+11,y+14),(x+30,y-1),(x+17,y-6),
                 (x+14,y-8),(x+9,y-4),(x+12,y+1),w=2.2)
        a.stroke((x+46,1),(x+57,40),(x+6,64),(x+23,y-17),w=1)
    a.stroke((30,148),(81,99),(0,93),(49,71),(97,54),(58,137),(126,86),w=2.7)
    a.stroke((43,144),(91,99),(10,89),(57,78),(78,81),(60,107),(96,107))
    for x,y in [(99,53),(151,41),(173,68),(201,98),(191,131)]:
        a.stroke((x+16,y+14),(x,y+20),(x-8,y-7),(x+14,y-5),
                 (x+31,y),(x+12,y+12),(x+10,y+5),w=1.45)
    # Mane, temple fins and the swept-back horns.
    a.shape((281,8),(388,-8),(459,31),(486,83),(469,148),(325,151),(287,122),
            (222,115),(240,85),(207,64),(225,24),c=INK)
    for i in range(6):
        y=36+i*18
        d=138-8*i
        a.stroke((392,y),(452,y+23),(450,y-42),(392+d,y+13+i*6),
                 (466,y+10),(459,y+34),(401,y+12),w=2.1)
        a.stroke((401,y+6),(452,y+19),(441,y-20),(387+d,y+14),w=1.1,c=143)
    a.shape((359,37),(404,16),(425,-9),(419,19),(433,14),(395,40),(368,49))
    a.stroke((381,36),(402,29),(409,18),(423,-4),c=INK,w=1.8)
    a.stroke((403,70),(445,48),(469,71),(477,36),(466,70),(447,87),(410,94),w=2.7)
    for j in range(4):
        a.stroke((408,75+j*4),(433,62+j*4),(445,73+j*5),(466,57+j*3),w=1)
    # Raised muzzle, nose, cheek ridge and eye.
    a.stroke((224,65),(188,44),(204,22),(228,30),(269,40),(277,41),(311,20),
             (337,4),(360,27),(395,20),w=3.1,c=WHITE)
    a.stroke((209,41),(222,35),(231,57),(221,54),(202,53),(241,44),(242,56),w=2.4)
    a.stroke((234,45),(267,63),(295,36),(313,32),(290,49),(329,68),(351,63),w=2)
    a.stroke((237,59),(265,69),(314,38),(355,78),w=1.2)
    a.stroke((323,39),(349,59),(370,20),(398,49),(385,44),(370,46),(364,52),
             (347,69),(328,47),(323,39),w=2.4,c=WHITE)
    a.shape((335,48),(351,48),(369,41),(354,56),(345,55),c=WHITE)
    a.shape((347,46),(354,46),(351,56),c=INK)
    a.stroke((321,36),(337,47),(355,25),(381,34),(395,38),(411,57),(401,71),w=2.1)
    a.stroke((309,32),(340,-1),(346,43),(396,26))
    a.stroke((311,45),(316,67),(365,62),(390,103),(374,61),(402,75),(386,58),w=2.2)
    for j in range(3):
        a.stroke((267+j*9,55),(286+j*9,50),(309+j*9,70),(324+j*9,65+j*5),w=.9)
    a.stroke((218,55),(227,60),(248,70),(275,66),w=1)
    a.stroke((334,91),(364,103),(352,117),(378,120),w=1)
    # Open jaws, serrated gums, individual fangs and the trailing whiskers.
    a.stroke((217,60),(255,84),(322,49),(363,105),(343,95),(306,143),(232,131),
             (194,123),(203,102),(227,111),(268,127),(326,98),(342,104),w=3,c=WHITE)
    a.stroke((223,67),(272,87),(316,58),(350,101),w=1.3)
    a.stroke((213,116),(246,146),(307,111),(334,109))
    for x,y,h in [(232,70,27),(250,73,10),(264,73,16),(278,74,7),(291,76,10),
                  (306,79,7),(318,83,6),(239,116,-10),(257,115,-19),(274,113,-9),
                  (289,108,-9),(303,104,-7)]:
        a.shape((x,y),(x+4,y+h),(x+10,y))
        a.line([(x+4,y),(x+4,y+h*.7)],1,INK)
    a.stroke((221,118),(198,114),(227,80),(191,85),(161,89),(186,104),(198,92),w=1.6)
    a.stroke((225,51),(261,27),(222,5),(196,24),(163,41),(194,85),(162,99),w=2)
    a.stroke((254,132),(301,155),(386,118),(403,165),w=2.2)
    a.stroke((314,129),(400,94),(364,138),(441,155),w=1.5)
    a.stroke((355,74),(398,96),(418,107),(445,162),w=2.4)
    return a.ready()


def spine():
    a=Etching(800,150)
    a.body(lambda t:(860*t-30,77+33*sin(4*pi*t)),lambda t:45-8*sin(pi*t),10)
    return a.ready()


def crest():
    a=Etching(185,185)
    a.body(lambda t:(87+40*sin(2*pi*t+.64),15+t*153),lambda t:12+5*sin(pi*t),5)
    for x,y,d in [(76,52,1),(110,130,-1)]:
        def p(u,v): return x+d*u,y+d*v
        a.stroke(p(29,-27),p(-2,-60),p(-39,-15),p(-11,9),w=3)
        a.shape(p(11,-19),p(-5,-20),p(-27,-29),p(-15,-13),p(-21,0),p(-4,17),p(19,13),
                p(5,8),p(22,5),p(9,-2),p(11,-9),p(23,-16),p(7,-12),c=WHITE)
        a.line([p(-6,-11),p(1,-5),p(9,-7)],2.5,INK)
        a.line([p(-7,7),p(5,3),p(11,7)],2,INK)
        a.stroke(p(10,2),p(29,-5),p(32,19),p(12,21),w=1.3)
        for j in range(4):
            a.stroke(p(-9,5-j*4),p(-23,3-j*3),p(-18,-9-j*5),p(-28,-2-j*6),w=1.2)
    for x,y,d in [(8,6,1),(177,179,-1),(177,6,-1),(8,179,1)]:
        s=1 if y<92 else -1
        a.stroke((x+45*d,y),(x+7*d,y),(x+1*d,y+11*s),(x,y+45*s),w=2)
        a.stroke((x+18*d,y+10*s),(x+49*d,y+32*s),(x+4*d,y+41*s),(x+16*d,y+23*s),w=2)
    return a.ready()

def make_skin():
    scales, medallion, top = serpent(), crest(), spine()
    rng=Random(7242)
    def pixel(bone,cube,face,i,j,w,h,base):
        mat=cube.material
        if mat in ('de_black','de_bore') or not mat.startswith("de_"):
            return None
        _,y0,z0=cube.origin
        _,dy,dz=cube.size
        u,v=(i+.5)/w,(j+.5)/h
        side=face in ('east','west')
        if face=='east': u=1-u
        y=y0+dy*(1-v)
        z=z0+dz*u
        edge=min(i,j,w-i-1,h-j-1)
        shade=(25 if edge==0 else 0)+rng.uniform(-4,4)
        shade+=14 if face=='up' else -10 if face=='down' else 0
        mask=0
        if mat=='de_grip':
            if side:
                mask=medallion[int(370*u),int(370*v)]
            tint=(55,14,46)
            shade+=5*cos(13*u+2*sin(7*v))+4*sin(37*u+11*v)
        elif mat in ('de_slide','de_barrel','de_flute'):
            tint=(44,53,55)
            shade+=10*cos((y-5.75)*4)+4*sin(z*1.7+y*3)
            if side and 4.5<y<6:
                mask=scales[int((z+5.5)*200),int((6-y)*200)-(4 if -2.35<z<-1.75 and y<5.9 else 0)]
            elif face=='up':
                mask=top[int((z0+dz*v+5.5)*200),int(u*300)]
            elif face=='south':
                mask=scales[int(1599-abs(u-.5)*340),int((6-y)*200)%300]
        else:
            tint=(63,74,75) if mat=='de_frame' else (30,37,39)
            shade+=12*sin(9*u+v) if mat=='de_frame' else 0
        if mask:
            highlight=10*cos(y*5+z)
            tint=tuple(k+(m-k)*mask/244 for k,m in zip(tint,(222+highlight,242+highlight,235+highlight)))
        return tuple(max(0,min(255,round(k+shade))) for k in tint)
    return pixel


if __name__=='__main__':
    export('deagle','kumicho_dragon',make_skin(),scale=SCALE)
