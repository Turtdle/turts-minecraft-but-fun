"""Bake the engraved Desert Eagle variants. Run this file to regenerate 2K atlases."""
from math import pi, sin, cos
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import gun_skins as skins


def medallion():
    # Twin eagle heraldry in the pebbled grip.
    im = Image.new('L', (400,400))
    d = ImageDraw.Draw(im)
    for r,width in ((182,10),(161,4),(143,2)):
        d.ellipse((200-r,200-r,200+r,200+r),outline=255,width=width)
    for k in range(48):
        a = k*pi/24
        x,y = 200+151*cos(a),200+151*sin(a)
        d.ellipse((x-3,y-3,x+3,y+3),255)
    for sign in [-1,1]:
        def polygon(points):
            d.polygon([(200+sign*x, y) for x,y in points],255)
        for k in range(6):
            h = k*14
            polygon([(22,173+h*.45),(94-h*.33,129+h),(118-h*.42,107+h*1.5),
                     (111-h*.5,144+h*1.5),(56-h*.35,171+h),(22,181+h*.45)])
        polygon([(2,162),(23,119),(41,110),(58,117),(62,132),(36,126),(23,158),(30,197),(0,222)])
        polygon([(0,214),(31,234),(47,232),(68,260),(91,262),(87,277),(68,268),
                 (55,278),(55,267),(36,246),(10,245)])
        polygon([(0,214),(12,214),(21,270),(48,302),(17,291),(11,317),(0,325)])
    d.polygon([(162,67),(188,91),(200,58),(212,91),(238,67),(226,106),(174,106)],255)
    d.polygon([(155,178),(200,190),(245,178),(233,224),(200,252),(167,224)],0,outline=255,width=7)
    d.polygon(star(200,211,22),255)
    return im


def star(x,y,r):
    return [(x+sin(i*pi/5)*r*(.44 if i%2 else 1),y-cos(i*pi/5)*r*(.44 if i%2 else 1)) for i in range(10)]


def wings():
    im = Image.new('L',(1024,224))
    d = ImageDraw.Draw(im)
    for n in range(3):
        x,y = 28*n,40+49*n
        d.polygon([(x,y),(970-4*n,y),(1002-4*n,y+21),(970-4*n,y+42),(x+23,y+42)],255)
    d.ellipse((139,8,347,216),0)
    d.ellipse((144,13,342,211),outline=255,width=14)
    d.polygon(star(243,112,94),255)
    d.polygon(star(243,112,46),0)
    return im


def scroll():
    im = Image.new('L',(384,194))
    d = ImageDraw.Draw(im)
    # Alternating inward and outward volutes with bead terminals.
    for pts in [
         [(23,128),(6,29),(90,-6),(133,46),(162,79),(121,114),(97,87),(75,64),(111,44),(112,66)],
         [(22,102),(17,155),(72,119),(65,101),(70,79),(47,63),(27,85)],
         [(23,111),(20,144),(62,159),(42,177),(25,191),(10,168),(26,163)],
         [(44,54),(85,30),(13,3),(17,35)],
         [(70,26),(40,62),(83,55),(85,38)],
         [(131,44),(174,83),(207,-10),(245,26),(265,56),(220,73),(213,50),(207,22),(234,33),(230,41)],
         [(177,44),(146,32),(167,6),(187,22)],
         [(167,54),(146,73),(180,95),(193,72)],
         [(242,28),(281,58),(287,-6),(326,28),(352,50),(368,24),(359,18)],
         [(244,55),(257,74),(283,58),(277,48)]]:
        path = []
        for i in range(0,len(pts)-1,3):
            path.extend(skins.curve(*pts[i:i+4]))
        d.line(path,255,width=10,joint='curve')
        x,y = path[-1]
        d.ellipse((x-8,y-8,x+8,y+8),255)
    for x,y in [(156,18),(203,20),(62,141),(289,55),(313,49),(373,34)]:
        d.ellipse((x-5,y-5,x+5,y+5),255)
    return im


def ink(im,x,y):
    h,w = im.shape
    return im[np.clip((y*h).astype(int),0,h-1),np.clip((x*w).astype(int),0,w-1)]*((x>=0)&(x<1)&(y>=0)&(y<1))


def fade(x):
    return np.clip(x,0,1)


def band(x,w):
    return np.exp(-(x/w)**2)


def mix(a,b,k):
    return a + (b-a)*k[...,None]


def tone(color,value):
    return np.array(color)+value[...,None]


def raised(paint,mask,foil,scale=1):
    # Shallow cuts catch the light on top and throw a thin shadow below.
    if not mask.any():
        return paint
    bevel = np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)))/255
    paint = mix(paint,paint*.25,fade(bevel*2.6)*scale)
    light = 110*scale*(np.roll(mask,-1,0)-np.roll(mask,1,0))
    return mix(paint,foil+light[...,None],mask)


class Classic:
    def __init__(self,finish):
        self.kind = finish
        self.crest = np.asarray(medallion())/255
        self.scroll = np.asarray(scroll())/255
        self.wings = np.asarray(wings())/255
        self.rng = np.random.default_rng(137)
        stamp = Image.new('L',(650,68))
        ImageDraw.Draw(stamp).text((325,34),"TURT'S ARMORY     .50 AE     MARK XIX",font=ImageFont.load_default(size=31),anchor='mm',fill=255)
        self.stamp = np.asarray(stamp)/255

    def __call__(self,bone,cube,face,i,j,w,h,base):
        if i==0 and j==0:
            self.pixel = self.coat(bone,cube,face,w,h)
        if self.pixel is not None:
            return self.pixel[i,j]

    def coat(self,bone,cube,face,w,h):
        m = cube.material
        if not m.startswith('de_') and m!='bright_steel':
            return None
        pilot = self.kind=='pilot'
        black = self.kind=='conspiracy'
        heir = self.kind=='heirloom'
        side = face in ('east','west')
        j,i = np.mgrid[:h,:w]
        u,v = (i+.5)/w,(j+.5)/h
        s = 1-u if face=='east' else u
        edge = np.minimum(np.minimum(i,w-1-i),np.minimum(j,h-1-j))
        x0,y0,z0 = cube.origin
        dx,dy,dz = cube.size
        z = z0 + dz*(s if side else v if face=='up' else 1-v)
        y = y0 + dy*(1-v)
        grit = self.rng.normal(0,1.9,u.shape)
        spec = 18*band(v-.13,.065)+11*band(v-.24,.19)-16*band(v-.94,.1)
        brushed = grit+self.rng.normal(0,2,(h,1))+spec+8*np.sin(z*1.47+y*.6)
        gold = tone((223,167,60),grit+26*np.sin(y*8+z*3)+spec)
        if m=='de_bore':
            if not black:
                return None
            paint = tone((9,9,9),grit)
        elif m=='de_grip':
            # Pebbled leather with a burnished rim above the butt.
            rim = np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
            leather = (93,66,47) if pilot else (43,43,42) if black else (23,21,22)
            relief = 2*grit+11*band(rim-.03,.013)-9*band(rim-.006,.012)+13*band(u-.13,.14)
            paint = tone(leather,relief if not heir else .58*relief)
            if side:
                crest = ink(self.crest,(u-.5)/.55+.5,(v-.38)/.55+.5)
                paint = raised(paint,crest,gold if black else paint*.76,1 if black else .26)
            if black:
                paint = mix(paint,gold*.82,((v>.966)&(v<.982)))
        elif m in ('de_barrel','de_flute','de_slide','bright_steel'):
            if black:
                paint = tone((45,44,43) if y0>=5.5 else (33,33,32),brushed*.41)
            elif heir:
                silver = (225,219,212) if bone=='barrel' else (106,98,91)
                paint = tone(silver,brushed)
                if bone=='barrel' and side:
                    paint = mix(paint,tone((115,104,92),brushed),fade((4.99-y)*45))
                    enamel = fade((z+1.56+(y-5.45)*.94)*13)*fade((y-5.23)*18)
                    paint = mix(paint,tone((36,32,32),brushed*.65),enamel)
            else:
                paint = tone((169,170,166) if bone=='barrel' else (119,117,112),brushed)
            if m=='de_flute':
                paint -= 12
            if m=='de_slide' and y0==4.5:
                paint *= .59 if not black else .88
            if side:
                if z0==1.0 and m=='de_slide':
                    cut = ((z-y*.24)*8)%1
                    paint += (band(cut-.13,.08)*20-band(cut-.34,.14)*33)[...,None]*(.42 if black else 1)
                if black:
                    paint = mix(paint,gold+32,((y>4.535)&(y<4.585)&(z>-4.93)))
                if bone=='barrel' and pilot:
                    wing_u = (z+5.38)/4.33
                    badge = ink(self.wings,wing_u+.3*(wing_u-.237)*band(wing_u-.237,.14),(5.48-y)/.72)
                    paint = raised(paint,badge,gold-18)
                if heir:
                    motif = ink(self.scroll,(z+5.48)/1.07,(5.98-y)/.49)
                    motif += ink(self.scroll,(z+4.98)/.98,(y-4.53)/.45)
                    motif += ink(self.scroll,(-1.04-z)/1.16,(5.99-y)/.49)
                    motif += ink(self.scroll,(1.61-z)/.96,(y-5.54)/.42)
                    paint = raised(paint,motif,gold)
                stamp = ink(self.stamp,(z+4.23)/3.14 if face=='west' else (-1.09-z)/3.14,((5.88 if pilot else 5.008)-y)/.265)
                paint = mix(paint,paint+(14 if black else -24),stamp)
            elif face=='up' and heir:
                if z0==-4.75:
                    filigree = ink(self.scroll,(v-.016)/.32,(.987-u)*2.1)
                    filigree += ink(self.scroll,(.983-v)/.32,(u-.015)*2.1)
                    paint = raised(paint,filigree,gold)
                elif y0==5.5 and z0==0:
                    paint = raised(paint,ink(self.scroll,(.99-v)/.45,(.99-u)*2.35),gold)
            elif face=='north' and z0==-5.5 and black:
                r = np.hypot((u-.5)*dx,y-5.5)
                paint = mix(paint,gold+39,fade((.5-r)*100)*fade((r-.416)*100))
        else:
            paint = tone((35,35,35) if black else (77,70,65) if heir else (99,97,94),brushed*(.38 if black else .7))
            if m=='de_black':
                paint = tone((36,34,34),brushed*.62)
            if m in ('de_mag','de_inner'):
                paint *= .57
            if pilot and (bone in ('trigger','controls') or m=='de_black' and bone=='slide'):
                paint = gold-14
            if heir and bone=='receiver' and side:
                paint = raised(paint,ink(self.scroll,(z-1.45)/1.04,(4.48-y)/.45),gold)
            if bone=='receiver' and z0==2.5 and m=='de_black' and black:
                paint = mix(paint,gold,((y*12)%1<.35))
        paint += ((18 if black else 31)*(edge==0)-8*(edge==1))[...,None]
        return Image.fromarray(np.clip(paint,0,255).astype(np.uint8)).load()


if __name__ == '__main__':
    for name in ('heirloom','conspiracy','pilot'):
        skins.export('deagle',name,Classic(name),scale=64)
