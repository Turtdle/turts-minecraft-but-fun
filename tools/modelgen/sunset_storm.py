"""Sunset Storm. Engraved red copper, layered waves and a wind spirit on the grip."""
import math
from PIL import Image,ImageDraw
import numpy as np
import gun_skins as g

def engraving():
    art=Image.new("RGB",(840,360),"#812b20")
    pen=ImageDraw.Draw(art)
    # Distant sun in the lacquer, with hand-cut rays and drifting bands of mist.
    for i in range(81):
        a=i*math.pi/81
        pen.line((320,114,320+600*math.cos(a),114-600*math.sin(a)),"#b1432b",2)
    pen.ellipse((269,55,371,157),"#da5532","#571b17",3)
    for i in range(6):
        pen.line((275+3*i,75+6*i,391+4*i,75+6*i),"#9c3521",2)
    for x,y in [(35,69),(142,90),(415,62),(643,31),(720,72),(120,39)]:
        for i in range(3):
            pen.rounded_rectangle((x-i*15,y+i*5,x+88-i*19,y+i*5+5),3,"#b34b36",outline="#571c15")
    def wave(x,y,w,h,d,k):
        # Crests in silhouette, windblown spray, then fine engraved contour strokes.
        def path(t):
            return [(x+d*round(w*a),y+round(h*(b+t*(1-.42*a)))) for a,b in [
                (0,1),(.17,.94),(.33,.79),(.57,.41),(.68,.23),(.78,.1),(.88,.04),
                (.97,.02),(1,.055),(.94,.08),(.91,.16),(.89,.28),(.9,.42),(.96,.67),(1.1,.91),(1.28,1.08)]]
        base=["#a43b26","#853022","#71231e","#9f3525"][k%4]
        pen.polygon(path(0)+[(x+d*round(1.28*w),y+h*2),(x,y+h*2)],base)
        for j in range(0,150,6):
            pen.line(path(j/100),"#421317" if j%18 else "#5e1913",2)
        pen.line(path(0),"#e47951",3)
        for i in range(6):
            sx=x+d*(w-6*i)
            sy=y+int(h*.05)+i*i//2
            pen.arc((sx-7,sy-6,sx+7,sy+9),168,366,"#ec9062",2)
            pen.ellipse((sx-2,sy-11-i,sx+1,sy-8-i),"#f5996d")
    for k,(x,y,w,h,d) in enumerate([
        (1,72,152,100,1),(137,99,121,72,1),(555,69,156,116,-1),(480,45,169,132,1),(824,63,135,102,-1),
        (318,100,162,110,1),(217,107,113,120,-1),(686,97,166,118,-1),(58,131,189,110,1),
        (413,119,109,129,-1),(586,139,159,105,1),(823,130,116,130,-1),(0,170,89,82,1),
        (267,166,172,116,1),(562,175,94,109,-1),(160,192,101,110,1)]):
        wave(x,y,w,h,d,k)
    return art

def spirit(art):
    img=art.crop((440,45,640,245))
    p=ImageDraw.Draw(img)
    ink="#390f16"
    # Windblown hair and robe around an angular mask.
    p.ellipse((50,7,175,146),"#521419",ink,4)
    for j in range(15):
        p.arc((61+j*3,12+j*2,191+j*4,100+j*3),180,360,"#a4422e",2)
    p.polygon([(80,26),(131,44),(145,76),(127,102),(123,129),(94,137),(66,116),(60,94),(46,80),(62,70),(60,45)],"#ca5a3d",ink,4)
    p.polygon([(62,54),(83,66),(119,51),(101,72),(84,77),(71,73)],ink)
    p.line([(83,70),(103,65),(96,73),(86,72)],"#ffb27e",3)
    p.ellipse((87,68,92,73),ink)
    p.line([(65,59),(68,76),(55,85),(71,89),(78,84)],ink,4)
    p.line([(55,101),(84,98),(107,88),(96,102),(82,106),(66,105)],ink,5)
    p.line([(66,101),(89,99)],"#e99665",3)
    p.line([(108,79),(116,72),(102,90)],ink,2)
    for j in range(8):
        p.line([(68+j*6,112),(91+j*4,130),(90+j*3,162),(64+j*2,179)],ink,3)
    for j in range(10):
        p.line([(206,96+j*7),(147,120+j*6),(100,163+j*6),(25,207+j*5)],"#e68350" if j%3==0 else ink,3)
    return img

def finish():
    art=engraving()
    grip=np.asarray(spirit(art)).astype('f')
    side=np.asarray(art).astype('f')
    def surface(bone,cube,face,i,j,w,h,base):
        m=cube.material
        if m in ("de_inner","de_bore","bright_steel") or bone in ("rear_sight",): return None
        if not m.startswith("de_"): return None
        u,v=(i+.5)/w,(j+.5)/h
        if face=="east": u=1-u
        x,y,z=cube.origin
        dx,dy,dz=cube.size
        if face in ("west","east"):
            z+=dz*u
            y+=dy*(1-v)
        elif face in ("up","down"):
            z+=dz*(v if face=="up" else 1-v)
            y+=(dy if face=="up" else 0)+dx*(u-.5)
        else:
            z+=(dz if face=="south" else 0)+dx*(u-.5)
            y+=dy*(1-v)
        rgb=side[int((6.4-y)*100)%360,int((z+5.65)*100)%840]
        if m=="de_grip" and face in ("east","west"): rgb=grip[int(v*200),int(u*200)]
        if m=="de_black" and bone!="slide":return None
        if m=="de_mag":rgb=(63,30,28)
        if m=="de_black":rgb=(191,80,50)
        light=(i*31^j*177)%12-6
        light+=int(16*math.sin(y*4+z*.8)+51*math.exp(-((y-5.45)/.13)**2))
        if min(i,j,w-i-1,h-j-1)<2:light+=25
        if face=="up":light+=23
        if face=="down":light-=28
        return tuple(min(255,max(0,int(c)+int(light*s))) for c,s in zip(rgb,(1,.62,.42)))
    return surface

if __name__=="__main__":
    g.export("deagle","sunset_storm",finish(),scale=64)
