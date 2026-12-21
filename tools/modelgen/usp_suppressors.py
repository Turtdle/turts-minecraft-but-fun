"""Paint only the removable USP muzzle bone. Use its local position across all three shell pieces."""
from math import cos, sin, pi, exp
from functools import lru_cache
from PIL import Image, ImageDraw
import gun_skins as g

@lru_cache(None)
def lacquer(skin):
    width,height=1000,360
    panel=Image.new('RGB',(width,height))
    p=ImageDraw.Draw(panel)
    if skin=='the_traitor':
        from usp_traitor import star,branch,G,W,B
        for x in range(width):
            t=max(0,min(1,(x-74)/500))
            p.line((x,0,x,height),(int(15+136*t),24,int(45-24*t)))
        for k,col in [(35,W),(92,'#be282c'),(246,'#9e1926')]:
            p.line(g.curve((k-40,390),(k-6,225),(k+227,120),(k+261,-18)),col,5 if k==35 else 11)
        branch(p,((405,0),(561,128),(772,20),(860,-18)),51)
        branch(p,((759,52),(705,125),(749,204),(578,246)),25)
        branch(p,((701,180),(726,159),(798,188),(841,131)),13)
        for x,y,a in [(576,242,2.76),(577,240,1.96),(572,242,1.1),(721,128,1.06),(833,134,-.1),(786,166,.83),(633,64,1.75),(131,263,-1.2),(248,284,-.88),(400,195,-1.1)]:
            p.polygon([(x+cos(a)*l-sin(a)*w,y+sin(a)*l+cos(a)*w) for l,w in [(0,0),(26,-10),(62,0),(26,9)]],W if x>500 else '#d3322a')
        for x,y,r in [(478,113,10),(837,208,18),(540,289,6),(696,48,10),(804,264,7)]:
            star(p,x,y,r)
        for x,y,color in [(509,205,G),(527,232,B),(487,226,'#c92527'),(531,193,'#d53224')]:
            p.rectangle((x,y,x+18,y+18),color)
        for k in range(895,1010,9):
            p.line([(k+6*sin(i*.07)+3*cos(i*.19+k),i) for i in range(height)],B,3)
    elif skin=='neo_noir':
        for y in range(height):
            t=max(0,min(1,(y-258)/72))
            p.line((0,y,width,y),(int(206-147*t),int(25+159*t),int(102+121*t)))
        p.polygon([(0,0),(1000,0),(1000,116),(0,163)],'#cbdcf0')
        for x in range(6,1000,9):
            p.line((x,12,x-83,129),'#afc8db',2)
        p.polygon([(0,149),(134,119),(251,122),(411,99),(516,133),(586,116),(783,130),(920,86),(1000,90),
                   (1000,239),(874,237),(746,264),(661,245),(619,261),(582,250),(486,284),(310,251),(262,267),
                   (194,255),(116,275),(59,241),(0,260)],'#201422')
        p.line(g.curve((0,135),(309,68),(380,158),(510,105)),'#46cff0',7)
        p.line(g.curve((480,107),(620,131),(725,131),(992,75)),'#fff8fc',6)
        for x,y,l in [(44,102,64),(97,292,53),(520,315,23),(631,143,42),(746,89,29),(826,253,61)]:
            p.polygon([(x,y),(x+l,y+10),(x+l*.4,y+11)],'#271729')
    else:
        p.rectangle((0,0,width,height),'#e8e6e5')
        p.line((0,79,1000,79),'#fffcf2',5)
        for i in range(3):
            p.line((812,249+i*10,917,249+i*10),['#b4d5de','#efc3da','#c4bfdc'][i],5)
    return panel.load()


def coat(skin,cube,face,i,j,w,h):
    u,v=(i+.5)/w,(j+.5)/h
    x,y,z=cube.origin
    dx,dy,dz=cube.size
    if face in ('west','east'):
        z+=dz*(u if face=='west' else 1-u)
        y+=dy*(1-v)
    elif face in ('up','down'):
        z+=dz*(v if face=='up' else 1-v)
        y+=(dy if face=='up' else 0)
    else:
        z+=dz if face=='south' else 0
        y+=dy*(1-v)
        x+=dx*u
        if z<-8.65 and x*x+(y-5.5)**2<.08:return 14,13,20
    f=max(0,min(.9999,(z+8.62)/5.04))
    t=max(0,min(.9999,(6.34-y)/1.68))
    rgb=lacquer(skin)[int(f*1000),int(t*360)]
    light=round(39*exp(-((t-.26)/.13)**2)-27*t)+((i*13^j*11)%5)-2
    if skin=='pearl':light=round(light*.55)
    for band in ((.028,.464,.865,.974) if skin=='neo_noir' else (.027,.48,.884,.974)):
        if abs(f-band)<(.009 if skin=='neo_noir' else .004):
            rgb=(29,20,33) if skin=='neo_noir' else (54,19,26) if skin=='the_traitor' else (177,174,172)
        elif abs(f-band-.01)<.004:light+=22
    if face in ('south','north'):light-=30
    if face=='up':light+=15
    return tuple(max(0,min(255,c+light)) for c in rgb)
