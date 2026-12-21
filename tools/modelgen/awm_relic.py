"""Two AWM finishes adapted to the shared rifle UVs. Run to bake both ports."""
from math import sin, cos, pi, hypot
from PIL import Image, ImageDraw

SCALE = 32  # 2048 x 2048
P = 4*SCALE
NAVY = "#0c182c"
INK = "#060f1d"
GREY = "#435578"
FROST = "#b5d6f5"
GILT = "#e8d8a7"
IVORY = "#fff5db"
BLUE = "#478de6"
BRONZE = "#8c492c"
RED = "#82271b"
BLACK = "#422122"
RUST = "#d95628"
AMBER = "#ffb242"
SAGE = "#7cc8a3"


class Panel:
    """Unwrap all body faces onto one plane in model space."""
    def __init__(self, base):
        self.sheet = Image.new("RGB",(30*P,9*P),base)
        self.draw = ImageDraw.Draw(self.sheet)

    @staticmethod
    def xy(z,y):
        return round((z+18)*P),round((8-y)*P)

    def line(self,color,width,*points):
        self.draw.line([self.xy(*p) for p in points],color,round(width*P),joint="curve")

    def poly(self,color,*points,edge=None):
        self.draw.polygon([self.xy(*p) for p in points],color,outline=edge,width=round(P*.034))

    def disk(self,x,y,r,color):
        self.draw.ellipse([self.xy(x-r,y+r),self.xy(x+r,y-r)],fill=color)

    def texture(self):
        return self.sheet.resize((30*SCALE,9*SCALE),Image.Resampling.LANCZOS).load()


def gungnir():
    panel = Panel(NAVY)
    line,poly,disk = panel.line,panel.poly,panel.disk

    def cord(*points,width=.18):
        for shade,thickness in ((INK,1.45),(GREY,1),(NAVY,.64),(BLUE,.14)):
            line(shade,thickness*width,*points)

    def frost(x,y,r):
        # Cut sapphires in a quatrefoil frame.
        for color,scale in ((INK,1),(GILT,.86),(NAVY,.73),(BLUE,.5)):
            t = r*scale
            poly(color,(x-t,y),(x,y+t),(x+t,y),(x,y-t))
        poly(FROST,(x-.42*r,y),(x,y+.42*r),(x+.14*r,y))
        poly("#1654bc",(x+.42*r,y),(x,y-.42*r),(x-.14*r,y))

    def knot(x,y,r,petals=4):
        for phase,color in ((0,GREY),(pi,BLUE)):
            pts = []
            for i in range(257):
                a = i*pi/128
                t = r*(.69+.265*sin(petals*a+phase))
                pts.append((x+t*cos(a),y+t*sin(a)))
            line(INK,.155*r,*pts)
            line(color,.08*r,*pts)
            line(FROST,.018*r,*pts)
        frost(x,y,r*.36)

    def braid(start,end,y,r,period):
        for dy in (-r-.1,r+.1):
            line(GREY,.035,(start,y+dy),(end,y+dy))
        # Alternate which strand crosses above at every crossing.
        for i in range(round((end-start)/period)):
            x = start+i*period
            for sign in (-1,1):
                pts = [(x+j*period/40,y+sign*r*cos(j*pi/40)) for j in range(41)]
                cord(*pts,width=min(.16,r*.47))
            disk(x+.06,y,.045,GILT)

    braid(-16.48,-6.48,4.42,.32,.77)
    braid(-5.58,-2.0,3.48,.24,.60)
    braid(4.04,7.6,4.2,.36,.88)
    braid(4.5,9.9,1,.25,.6)
    for z in (-15.42,-12.5,-9.45,-6.6,-4.0,-2.1):
        frost(z,4.42,.4)
    for y in (4.99,5.05,5.87):
        line(GREY,.03,(-6.48,y),(3.43,y))
    # Long inlaid spear down the action.
    line(INK,.28,(-5.95,5.42),(3,5.42))
    line(GREY,.13,(-5.95,5.42),(3,5.42))
    line(FROST,.032,(-5.95,5.46),(3,5.46))
    poly(GREY,(-6.41,5.42),(-5.13,5.81),(-5.42,5.42),(-5.13,5.08),edge=INK)
    poly(GILT,(-6.33,5.42),(-5.25,5.72),(-5.48,5.42))
    for i in range(13):
        z = -5.18+i*.46
        line(BLUE,.04,(z,5.77),(z+.22,5.49),(z+.32,5.77))
    for sign in (-1,1):
        cord(*[(i/48,4.5+sign*(.24+.16*sin(i*pi/27))) for i in range(-293,165)],width=.11)
    knot(-.06,4.36,.92,5)
    knot(2.56,4.48,.63)
    knot(8.86,3.08,1.28,6)
    knot(1,2.55,1.03,4)
    knot(1,.92,.77,4)
    for i in range(3):
        for sign in (-1,1):
            z = 1+sign*.87
            line(GREY,.03,(z,.2),(z,4))
            frost(z,.7+i*1.12,.14)
    # Border the butt with runes.
    for i in range(6):
        z=6.71+.54*i
        line(GILT,.044,(z,5.32),(z,6.15))
        if i%3==0:
            line(FROST,.044,(z,6.15),(z+.31,5.81),(z,5.64),(z+.31,5.31))
        elif i%3==1:
            line(FROST,.044,(z,5.62),(z+.31,5.81),(z+.31,6.15))
        else:
            line(FROST,.044,(z,6.12),(z+.31,5.8),(z,5.43))
            line(GILT,.044,(z+.31,6.12),(z,5.8))
    return panel.texture()


def hydra():
    panel = Panel(RED)
    line,poly,disk = panel.line,panel.poly,panel.disk

    # A low sun behind the three heads with fine leaf and sand patterns.
    for x,y,r in ((-.28,4.28,1.97),(8.94,2.93,1.35)):
        for n in range(42):
            a = n*pi/21
            line(RUST,.026,(x,y),(x+r*1.63*cos(a),y+r*1.63*sin(a)))
        disk(x,y,r,BLACK)
        disk(x,y,r-.06,RUST)
        disk(x,y,r-.14,AMBER)
    for n in range(32):
        x = -16.6+n*.77
        line("#b33b1f",.026,(x,4.23),(x+.37,4.8),(x+.77,4.23))
        for i in range(4):
            y = 4.14+i*.19
            disk(x+i*.18,y,.034,GILT)
    for y in (3.83,3.9):
        line(AMBER,.027,(-16.5,y),(-6.5,y))

    def snake(a,b,c,d,r):
        def point(t,offset):
            s = 1-t
            x,y = (x*s**3+3*p*s*s*t+3*q*s*t*t+z*t**3 for x,p,q,z in zip(a,b,c,d))
            u,v = ((p-x)*s*s+2*(q-p)*s*t+(z-q)*t*t for x,p,q,z in zip(a,b,c,d))
            f = r*offset*(1.2-.3*t)/hypot(u,v)
            return x-f*v,y+f*u
        for w,color in ((1,BLACK),(.93,BRONZE),(.82,GILT),(.69,IVORY)):
            poly(color,*(point(i/100,w) for i in range(101)),*(point(i/100,-w) for i in range(100,-1,-1)))
        length = sum(hypot(u-x,v-y) for (x,y),(u,v) in zip((a,b,c),(b,c,d)))
        steps = max(8,int(length/.36))
        for i in range(1,steps):
            t = i/steps
            line(BRONZE,.022,point(t,-.95),point(t+.22/steps,-.28))
            line(RED,.046,point(t,-.2),point(t+.3/steps,.29),point(t,.68))
            line(AMBER,.032,point(t+.17/steps,-.2),point(t+.47/steps,.29),point(t+.17/steps,.68))
        for off in (-.27,-.15,.8):
            line(BRONZE,.028,*(point(i/80,off) for i in range(81)))

    def head(x,y,s,sign):
        def p(a,b):
            return x+sign*a*s,y+b*s
        def shape(c,*verts,edge=BLACK):
            poly(c,*(p(a,b) for a,b in verts),edge=edge)
        shape(GILT,(-.91,.32),(-.45,.59),(.23,.56),(.51,.39),(.83,.24),
              (.96,.01),(.86,-.13),(.3,-.04),(-.06,-.13),(-.61,-.45))
        shape(BRONZE,(-.7,.41),(-.11,.36),(.61,.38),(.4,.18),(-.04,.07))
        shape(IVORY,(-.5,.42),(-.89,.84),(-.27,.54),(.29,.55),(.42,.4),edge=BRONZE)
        shape(RED,(-.3,-.07),(.3,.04),(.84,-.08),(.26,-.55),(-.2,-.54))
        shape(GILT,(-.45,-.22),(-.07,-.46),(.66,-.55),(.43,-.73),(-.14,-.69))
        for xx in (.15,.68):
            shape(IVORY,(xx-.09,0),(xx+.12,-.045),(xx+.11,-.27),(xx-.01,-.48),edge=BRONZE)
        for r,c in ((.164,BLACK),(.119,SAGE),(.054,INK)):
            disk(*p(.15,.24),s*r,c)
        disk(*p(.09,.29),s*.032,IVORY)
        disk(*p(.74,.13),s*.044,BLACK)
        line(RED,.04,p(.42,-.36),p(1.1,-.25),p(1.52,-.44))
        line(RED,.04,p(1.06,-.25),p(1.41,-.18))
        for k in range(4):
            line(BRONZE,.018,p(-.5+k*.14,.14),p(-.32+k*.14,-.08))

    # The fore-end snake and two opposed open jaws above the action.
    snake((-6.4,4.37),(-10,5.42),(-12.4,3.79),(-14.25,4.51),.29)
    head(-14.72,4.53,.68,-1)
    snake((-.15,3.6),(-1.93,5.35),(-3.11,2.0),(-4.23,3.88),.42)
    head(-4.57,4.36,1,-1)
    snake((9.23,2.28),(8.51,5.87),(4.25,2.4),(2.57,4.45),.4)
    head(2.95,4.97,.93,1)
    snake((-.3,3.65),(.33,5.81),(-.2,5.92),(-1.68,5.03),.43)
    head(-2.11,5.19,1.03,-1)
    # Tight coils on the butt and grip.
    snake((4.54,.88),(6.85,.55),(8.49,1.73),(9.5,1.15),.24)
    snake((9.38,1.25),(10.22,2.59),(7.46,2.13),(8.68,3.72),.38)
    head(8.67,3.06,.72,1)
    snake((1.36,-.22),(-.29,.69),(2.67,2.12),(.4,3.88),.41)
    for n in range(15):
        x = -6.33+n*.65
        poly(RUST,(x,5.98),(x+.2,5.98),(x+.3,5.69),(x+.08,5.84))
    return panel.texture()


def finish(hot):
    body = hydra() if hot else gungnir()
    light = (255,229,203) if hot else (250,242,205)
    dark = (103,42,31) if hot else (42,51,67)
    middle = (211,119,83) if hot else (172,158,113)
    accent = (210,61,24) if hot else (53,125,219)
    base = (123,42,23) if hot else (15,27,46)

    def pixel(bone,cube,face,i,j,w,h,original):
        x0,y0,z0 = cube.origin
        sx,sy,sz = cube.size
        u,v = (i+.5)/w,(j+.5)/h
        side = face in ("east","west")
        z = z0+sz*(u if face=="west" else 1-u if side else v if face=="up" else
                   1-v if face=="down" else float(face=="south"))
        y = y0+sy*(1 if face=="up" else 0 if face=="down" else 1-v)
        mat = cube.material
        scope = bone=="att_sniper_scope" and mat=="att_black"
        mag = bone=="magazine"
        butt = bone=="stock" and z0>=10
        tube = bone=="barrel" or bone=="handguard" and y>4.99
        rail = bone=="receiver" and y0==6
        if scope or tube or mag or butt or rail:
            if scope and -4.6<z0<-3.25:
                return accent if min(u,v,1-u,1-v)<.14 else middle if u<.3 else dark
            if scope or tube:
                bands = (-23.29,-22.99,-22.75,-21.96,-16.8,-16.46,-14.16,-7.54,-6.65)
                if scope:
                    bands = (-9.94,-9.68,-7.63,-7.25,-1.0,-.57,1.68,1.92)
                d = min(abs(z-ring) for ring in bands)
                if d<.07:
                    return accent if d<.032 else dark
                if d<.13:
                    return middle
            if not side:
                return middle if face=="down" else light
            if mag and hot:
                if y<1.6:
                    return dark
                return accent if y>2.54+.21*sin(z*13) else (249,168,66)
            a,b = (z,y) if not butt else (y,z)
            if hot:
                if (scope or butt or rail) and abs(((a+.23*sin(b*6))%.64)-.32)<.035:
                    return middle
                if tube and -19.1<z<-18.7 and ((a+b*.18)*9)%1<.41:
                    return middle
                return light
            # Different chisel work on the long barrel, scope and butt cap.
            if scope or butt:
                span = abs((v if not butt else u)-.5)
                scroll = abs(.31*sin(a*pi*1.6))
                if abs(span-scroll)<.039 or .4<span<.44:
                    return middle
                if abs(span-scroll-.07)<.028:
                    return dark
                return light
            if mag:
                r = abs((z+.1)%1-.5)+abs(y-2.24)*.63
                if r<.12:
                    return accent
                if .28<r<.34 or y<1.44:
                    return dark
                if .39<r<.45 or 1.68<y<1.76:
                    return middle
                return light
            if rail:
                return middle if abs(sin(z*10))<.38 else light
            row = abs(y-5.5)
            if -21.76<z<-17.13:
                f = abs(((z+.47*y)*9)%2-1)
                return middle if f<.36 and abs(z+19.5)<1.4 else light
            p = (a+row*.91)%.67
            if .03<p<.11:
                return dark
            if .14<p<.28:
                return middle
            return light
        # Continue the design across the ejection port in the closed pose.
        if bone=="bolt" and mat=="bright_steel" and face=="east":
            return body[int((z+18)*SCALE),int((8-y)*SCALE)]
        if bone=="stock" and z0==6.5 and hot:
            return light if v<.86 else middle
        if bone in ("stock","handguard","receiver","grip") and y0>=0:
            if bone=="receiver" and y0<3:
                return None
            if side:
                return body[int((z+18)*SCALE),int((8-y)*SCALE)]
            return dark if face=="down" else base
        return None
    return pixel


if __name__ == "__main__":
    from gun_skins import export
    export("awm","gungnir",finish(False),scale=SCALE)
    export("awm","desert_hydra",finish(True),scale=SCALE)

