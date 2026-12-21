"""AK-47 Autoexec. A black digital-camo chassis with cool racing stripes
that flow through the curved magazine and a small terminal print panel.
"""
from math import floor, hypot, radians, sin, cos
from PIL import Image, ImageDraw, ImageFont

BLUE = (77,144,251)
WHITE = (248,247,234)
DARK = (38,38,40)
BLACK = (22,22,24)
STEEL = (86,85,82)
GREY = (171,170,164)
CORAL = (255,99,104)
SCALE = 32


def blend(a,b,t):
    t = min(1.,max(0.,t))
    return tuple(round(x + (y-x)*t) for x,y in zip(a,b))


def spectrum(t):
    return blend(BLUE,WHITE,2*t) if t < .5 else blend(WHITE,CORAL,2*t-1)


def microprint():
    # Keep the print in its own rectangle for correct reading on either face.
    art = Image.new("RGB",(236,61),DARK)
    pen = ImageDraw.Draw(art)
    f = ImageFont.load_default(size=30)
    pen.text((1,0),"AUTOEXEC.CFG",font=f,fill=WHITE)
    pen.text((3,36),"AK-47    /    7.62    /    30",font=ImageFont.load_default(size=16),fill=WHITE)
    for i in range(20):
        pen.line((166+i*3,37,166+i*3,55),fill=WHITE,width=1+i%2)
    return art.resize((59,15),Image.Resampling.LANCZOS)


TYPE = microprint().load()


def noise(i,j):
    n = (i*17141 ^ j*96919) & 0xffffffff
    n ^= (n*34719)>>9
    return (n*131)%101


def camo(z,y):
    n = noise(floor(z*5),floor(y*5))
    m = noise(floor(z*10),floor(y*10))
    if n>82 or m>91:
        return WHITE
    if n>60:
        return GREY
    if n<10:
        return BLACK
    return DARK


def printwork(z,y,east):
    # A circular spectrum wraps from the handguard to the front trunnion.
    rad = hypot(z+4.63,y-4.14)
    if rad<.61:
        return WHITE
    if .65<rad<2.32 and z < -4.1:
        if (rad-.65)%.306 < .161:
            return blend(BLUE,CORAL,(4.76-y)*.87)
        return BLACK
    if z<-6.5:
        if y<4.57:
            return BLACK
        if y>5.86:
            return DARK if (floor(z*3)+floor(y*3))%2 else STEEL
        if 4.7<y<5.57:
            return camo(z,y)
        return (52,52,52)
    if z<-3.18:
        if y>6.4 and z<-4.4:
            return STEEL
        return GREY if noise(floor(z*17),floor(y*17))>95 else DARK

    if -2.96<z<-.9 and 5.48<y<5.57:
        return BLACK
    if -2.94<z<-1.71 and 5.15<y<5.4:
        if (floor(z*27)+floor(y*13))%5<2:
            return DARK
    text_base = 5.08 if east else 4.85
    if -.48<z<1.46 and text_base<y<text_base+.50:
        x = (z+.48)/1.94
        return TYPE[int((1-x if east else x)*59),int((text_base+.5-y)*30)]
    if 1.53<z<1.85 and text_base<y<text_base+.50:
        return WHITE if (floor(z*31)+floor(y*13))%3 else DARK
    if -3.08 < z < -.94+(5-y)*.27:
        if y<5.55 and noise(floor(z*15),floor(y*15))>94:
            return BLACK
        if abs(y-4.52)<.124 and -2.8<z<-1.92:
            return WHITE if abs(y-4.52)<.068 else BLACK
        return blend((64,132,237),(142,196,254),(y-4)*.43)
    if y>5.78:
        if (y-.04)% .25<.035:
            return STEEL
        return blend(BLUE,WHITE,(z+2.5)/5.28)
    if 4.36<y<4.51 and -.75<z<1.97:
        return WHITE if (z*26)%2<1.27 else BLACK
    if 4.24<y<4.32 and -.78<z<1.99:
        return GREY
    return DARK


def pixel(bone,cube,face,i,j,w,h,base):
    if bone not in ("receiver","handguard","stock","magazine_default","muzzle_default","barrel","grip","bolt"):
        return None
    x0,y0,z0 = cube.origin
    sx,sy,sz = cube.size
    u,v = (i+.5)/w,(j+.5)/h
    side = face in ("east","west")
    z = z0 + sz*(u if face=="west" else 1-u if side else v if face=="up" else
                  1-v if face=="down" else float(face=="south"))
    y = y0 + sy*(1 if face=="up" else 0 if face=="down" else 1-v)
    if bone=="magazine_default":
        if cube.material!="mag_steel":
            return DARK
        # Each curved mag section has its own pivot. Across = local Y.
        across = 1-(y-y0)/sy
        along = (4.03-y0-1+(z0+.5*sz-z))/4.77
        tone = spectrum(along)
        groove = (across*6)%1
        if across<.065 or across>.97:
            return BLACK
        if along>.77+.67*(.51-across):
            return STEEL if groove>.64 else DARK if groove>.18 else BLACK
        if .18<across<.25 and .23<along<.62:
            if (floor(along*62)+floor(across*49))%4<2:
                return DARK
        if groove<.18:
            return blend(tone,BLACK,.72)
        if groove<.26:
            return blend(tone,WHITE,.89)
        if groove<.48:
            return blend(tone,DARK,.3)
        return tone
    if bone=="stock":
        if cube.material!="ak_wood":
            return None
        if not side:
            return DARK
        a = radians(cube.rotation[0])
        _,py,pz = cube.pivot
        z,y = pz+cos(a)*(z-pz)+sin(a)*(y-py),py+cos(a)*(y-py)-sin(a)*(z-pz)
        if 9.43<z<9.54:
            return spectrum((5.42-y)*.43)
        if z>9.54:
            return (52,50,49) if (floor(z*32)+floor(y*12))%4 else DARK
        if 7.1<z and 3.18<y<4.07:
            return camo(z,y)
        if 4.07<=y<4.14:
            return GREY if z>6.1 else DARK
        return DARK if y<4.16 else (50,49,49)
    if bone=="barrel":
        if cube.material=="barrel_steel" and y0<6:
            return blend(BLUE,WHITE,(z+14.8)*.44) if v<.74 else GREY
        return None
    if bone=="muzzle_default":
        if cube.material=="port" or face in ("north","south"):
            return None
        return WHITE if .31<v<.39 else BLUE
    if bone=="grip":
        if sy<1 or not side:
            return DARK
        if z>1.52 and y>1.88:
            return spectrum((4-y)*.47) if .04<(y%.28)<.23 else BLACK
        if .51<z<1.66 and .63<y<3.47:
            return (78,75,73) if (y+.12*z)%.195<.08 else (51,50,49)
        return DARK
    if bone in ("receiver","bolt","handguard"):
        if y0<4 or cube.rotation[0] or (cube.material in ("port","bolt_steel") and bone!="bolt"):
            return None
        if not side:
            if face=="up" and (cube.material=="ak_cover" or y0>=6.25):
                if u<.08 or u>.92 or .47<u<.53:
                    return WHITE
                return blend(BLUE,WHITE,(z+2.5)/5.28) if z>-3.18 else STEEL
            return DARK
        return printwork(z,y,face=="east")
    return None


if __name__ == "__main__":
    from gun_skins import export
    export("ak47","autoexec",pixel,scale=SCALE)

