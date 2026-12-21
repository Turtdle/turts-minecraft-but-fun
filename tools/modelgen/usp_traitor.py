"""Tarot figure, serpent and engraved branches painted on the unsuppressed USP45."""
from math import sin,cos,pi
from PIL import Image,ImageDraw
import gun_skins as g

G='#e5b344'
W='#f7ede4'
B='#122b48'
R='#941515'
S=96


def star(d,x,y,r,c=W):
    d.polygon([(x+cos(i*pi/4)*(r if i%2==0 else .28*r),y+sin(i*pi/4)*(1.28*r if i%2==0 else .28*r)) for i in range(8)],c)


def branch(d,pts,width):
    a=g.curve(*pts)
    d.line(a,G,width+6,joint='curve')
    d.line(a,B,width,joint='curve')
    for u in (-.28,0,.28):
        d.line([(x,y+width*(u+.095*sin(j*1.74+u*9))) for j,(x,y) in enumerate(a)],G,3)


def leaf(d,x,y,i):
    a=(x+15*i,y+32)
    d.polygon([(x,y),(x+24*i,y+14),a,(x+10*i,y+21)],B,G,2)


def body(size):
    im=Image.new('RGB',size,R)
    p=ImageDraw.Draw(im)
    for y in range(size[1]):
        p.line([(0,y),(size[0],y)],(round(140+21*sin(y*.03)),24,24))
    return im,p


def slide():
    im,p=body((1200,452))
    p.line([(20,0),(0,250),(230,250),(286,0)],'#b73c33',4)
    for i in range(4): p.line([(279+338*i,0),(108+322*i,383)],G,4)
    branch(p,[(-20,5),(103,49),(201,52),(293,-31)],42)
    p.line([(131,43),(103,133)],B,8)
    for x,y,i in [(120,66,1),(116,86,-1),(113,100,1)]:leaf(p,x,y,i)
    # Gold scales laid inside the snake's outline.
    shape=g.curve((224,106),(353,98),(375,22),(438,-24))+[(609,-30)]+g.curve((609,-30),(449,81),(421,179),(331,225))+[(309,202),(340,193),(363,144),(271,136),(291,160),(252,146)]
    p.polygon(shape,'#ffc34c')
    mask=Image.new('L',im.size)
    ImageDraw.Draw(mask).polygon(shape,255)
    scaled=im.copy()
    q=ImageDraw.Draw(scaled)
    for y in range(-20,205,17):
        for x in range(208,632,24):
            a=x+y//17*9%24
            q.arc((a-16,y,a+16,y+41),-40,113,'#c47929',4)
    im.paste(scaled,mask=mask)
    p.line(shape+[shape[0]],B,10,joint='curve')
    p.line(shape+[shape[0]],G,3,joint='curve')
    p.ellipse((291,97,311,117),W)
    p.line(g.curve((359,160),(326,188),(258,191),(264,270)),W,4)
    p.line([(265,247),(253,269)],W,3)
    p.polygon([(308,141),(323,142),(309,161)],W)
    branch(p,[(1128,-26),(1071,184),(1277,209),(1078,360)],91)
    branch(p,[(1234,162),(1005,24),(751,151),(509,-11)],58)
    for x,y,i in [(589,36,1),(600,53,-1),(676,61,1),(899,67,-1),(906,86,1),(1040,65,-1)]:
        p.line([(x,y),(x+i*54,y+73)],B,11)
        for t,k in [(.45,-1),(.81,1),(1.12,-1)]:leaf(p,x+t*54*i,y+t*73,k)
    for s in [(772,22,13),(802,16,7),(944,180,17),(520,165,11),(110,206,8),(841,218,8)]:star(p,*s)
    for i,c in enumerate([G,W,B]):
        x=21+18*i
        p.rectangle((x,161+(i%2)*21,x+17,178+(i%2)*21),c)
    for y in [266,338]:p.line([(15,y),(104,y)],G,4)
    for x,l in [(24,40),(64,-40),(79,0),(96,0)]:p.line([(x,267),(x+l,338)],G,5)
    return im.load()


def grip():
    im,p=body((401,570))
    for i in range(10):
        x=41-i*9
        p.line(g.curve((x,100),(x-23,260),(x+80,331),(x+20,570)),B,4)
    for r in (104,91,83):
        p.line([(152+r*cos(i*pi/4),393+r*sin(i*pi/4)) for i in range(9)],G,3)
    for x,y,r in [(63,172,15),(125,208,12),(207,142,20),(169,247,7),(234,289,14),(228,470,12)]:star(p,x,y,r)
    # Suspended figure inside the octagonal halo.
    p.line([(143,0),(143,179)],G,5)
    for y in range(160,189,9):p.line([(129,y),(157,y)],G,5)
    p.line([(141,162),(159,340)],W,21)
    p.line([(135,184),(194,213),(153,303)],W,16)
    p.line([(158,297),(214,324),(158,365),(94,312),(147,306)],W,13)
    p.polygon([(133,276),(177,283),(170,366),(143,365)],W)
    p.ellipse((140,367,173,419),W)
    p.line([(262,0),(267,573)],G,4)
    for j in range(11):
        x=325+int(36*sin(j*.57))
        p.line([(x,j*58),(x+4,j*58+59)],B,121)
    for j in range(6):
        x=268+j*15
        p.line([(x+32*sin(k*.022+j*.13)+5*sin(k*.23),k) for k in range(570)],G,3)
    for k in range(-90,560,194):
        path=g.curve((404,k),(377,k+80),(205,k+53),(268,k+164))
        p.line(path,B,52,joint='curve')
        p.line(path,G,40,joint='curve')
        for x,y in path[::2]:p.arc((x-13,y-15,x+13,y+10),0,148,'#b76820',4)
    return im.load()


SIDE,GRIP=slide(),grip()


def pixel(bone,cube,face,i,j,w,h,base):
    m=cube.material
    if m in ('p_sights','white','p_magazine'):return None
    u,v=(i+.5)/w,(j+.5)/h
    if face=='east':u=1-u
    x,y,z=cube.origin
    dx,dy,dz=cube.size
    edge=min(i,j,w-i-1,h-j-1)
    if bone in ('controls','trigger'):return (104,66,52) if edge<3 else (43,32,36)
    if bone=='hammer':return 217,143,32
    if m=='p_baseplate':return 66,95,127
    if bone=='receiver' and y<4.2:return 48,26,29
    if bone=='barrel' and z< -3.5:return 18,37,57
    if face in ('east','west'):
        z+=dz*u
        y+=dy*(1-v)
        if bone=='grip':
            c=GRIP[int(z*200)%401,int((5-y)*200)%570]
        elif z>2.5:
            c=(24,45,68)
        else:
            s,t=int((z+3.5)*200)%1200,int((6.25-y)*200)%452
            if face=='east' and s<120 and 258<t<348:s=119-s
            c=SIDE[s,t]
    elif face=='up':
        z+=dz*v
        c=SIDE[int((z+3.5)*200)%1200,int(abs(x+dx*u)*165)]
    else:
        c=(22,48,69) if abs(u-.5)>.37 else (125,19,22)
        if abs(abs(u-.5)-.37)<.015:c=(228,172,47)
    shine=((i*67^j*29)%9)-4
    if edge<2:shine+=20
    if bone=='slide':
        shine+=max(0,round(69-235*abs(y-6.06)))
        if z>.96 and int(z*120)%18<3:shine-=24
    return tuple(max(0,min(255,a+shine)) for a in c)


if __name__=='__main__':
    path=g.export('usp','the_traitor',pixel,scale=S)
    model=g.build.load(g.icons.HERE/'guns/usp.py')
    model._pack()
    for bone in model.bones.values():
        for c in bone.cubes:
            if not c.skin:c.uv={name:tuple(a*S for a in rect) for name,rect in c.uv.items()}
    hidden=g.icons.hidden_bones(model,g.icons.default_attachments().get('usp',{}))
    g.preview(model,Image.open(path),hidden,g.PREVIEWS/'the_traitor-usp-profile.png',direction=(1.,-.09,-.05))
