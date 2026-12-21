"""Printstream Desert Eagle and USP. Pattern follows physical slide coordinates across moving parts."""
from math import sin
import numpy as np
from PIL import Image
import gun_skins as skins

SCALE = 32
METAL = {"de_barrel","de_slide","de_flute","bright_steel"}
INK = (46,48,58)


def prism(t):
    return tuple(int(206 + 42 * sin(t * 6.28 + k)) for k in (0,2.09,4.19))


def markings(z, y):
    # Coordinates start at the muzzle. Keep the key motifs clear of the rail.
    if 5.53 < y < 5.97:
        x = (z - 1.06) / .52
        if 0 < x < 4:
            d = abs(abs(x % 1 - .5) - abs(y - 5.75) / .47)
            if d < .17 and (x < 2 or d > .13):
                return INK
            if 2 < x < 3 and abs(x - 2.5) + abs(y - 5.75) / .47 < .26:
                return INK
        if abs(z - .71) < .155:
            a, b = abs(z - .71), y - 5.75
            if a - .135 < b < .097 - abs(a - .067) * .85:
                return INK
        if .23 < z < .43 or 3.22 < z < 3.42:
            if z % .1 < .065 and (y - 5.55) % .105 < .068:
                return INK
        if 3.53 < z < 4.18 and 5.56 < y < 5.76 and y % .075 < .043:
            return INK
        if 5.65 < z < 6.22 and abs(y - 5.73) < .115:
            a, b = (z - 5.65) % .29 - .145, y - 5.73
            if .089 < (a*a+b*b)**.5 < .114 or abs(b-a) < .018:
                return INK
    if 4.76 < y < 5.49:
        if .92 < z < 2.54 and 5.01 < y < 5.24 and z % .085 < .039:
            return INK
        if 2.56 < z < 3.19 and 5.01 < y < 5.24 and y % .08 < .05:
            return prism(z*.8 + y)
        if 1.06 < z < 2.53 and abs(y - 4.91) < .021:
            return INK
        a,b = abs(z - 4.32), abs(y - 5.1)
        if a + b < .28 and abs((z + y) % .21 - .105)<.067 and abs((z - y) % .21 - .105)<.067:
            return INK
        if 3.34 < z < 3.98 and abs(y-5.11) < .18 and (z+y) % .18 < .04:
            return (116,119,135)
        if .34 < z < .61 and abs(y - 4.98) < .14 and z % .145 < .095 and y % .145 < .095:
            return INK
    return None


def paint(bone,cube,face,i,j,w,h,base):
    s,t = (i + .5) / w, (j + .5) / h
    side = face in ('west','east')
    if face == 'east':
        s = 1-s
    m = cube.material
    grain = (i*73 ^ j*53 ^ i*j*7) % 7 - 3
    edge = min(i,j,w-i-1,h-j-1)
    if m in METAL:
        z = 5.5 + cube.origin[2] + cube.size[2]*(s if side else t if face=='up' else .5)
        y = cube.origin[1] + cube.size[1]*(1-t)
        if side:
            ink = markings(z,y)
            if ink:
                return ink
        if face == 'up' and bone=='barrel' and abs(s-.5)<.36:
            if abs(abs(s-.5) - abs((z*1.5)%1-.5)*.75)<.074:
                return INK
        lum = grain + (12 if edge == 0 else -6 if edge==1 else 0)
        if side and 6.34 < z < 7.94 and y < 5.53:
            r = (z + y*.23) % .214
            lum += -39 if r<.086 else 16 if r<.12 else 0
        if m == 'de_flute':
            lum -= 8
        if face=='south' and abs(s-.5) < .22 and .35<t<.65 and t%.1 < .05:
            return prism(s + t)
        return (208+lum,210+lum,221+lum)
    if m == 'de_grip' and side:
        if .12<s<.82 and .661<t<.814 and (t-.661)%.053 < .031:
            return prism(s*.8+t*.68)
        if .12<s<.53 and .19<t<.52 and t%.056<.016:
            return (15,17,22)
        if .72<s<.91 and .12<t<.31 and abs(abs(s-.815)+abs(t-.215)-.079)<.014:
            return (178,181,196)
    if m in ('de_frame','de_mag','de_inner','de_grip','de_black'):
        level = (42 if m=='de_grip' else 34 if m=='de_frame' else 25) + grain
        level += 20 if edge==0 else 0
        return level,level+3,level+9
    return None


def usp(bone,cube,face,i,j,w,h,base):
    m=cube.material
    side=face in ('west','east')
    s,t=(i+.5)/w,(j+.5)/h
    if face=='east':
        s=1-s
    z=3.5+cube.origin[2]+cube.size[2]*(s if side else t)
    y=cube.origin[1]+cube.size[1]*(1-t)
    edge=min(i,j,w-1-i,h-1-j)
    grain=(i*13^j*47^i*j*7)%8-4
    lum=grain+(19 if edge<2 else -10 if edge<4 else 0)
    if m=='p_slide':
        if side:
            # Fit the heart, crosses and fine status marks above the USP flank ledge.
            ink=markings(z*1.30,5.75+(y-5.78)*.71)
            if ink and z<4.35:
                return ink
            if 3.48<z<4.36 and 5.53<y<5.92 and y%.119<.073:
                return prism(z*1.2-y)
            if 4.4<z<5.68 and y>5.39:
                n=(z+.17*y)%.171
                lum+=-43 if n<.062 else 15 if n<.08 else 0
            if 2.7<z<3.32 and 5.5<y<5.86 and (y+z)%.13<.03:
                return INK
        if face=='up' and 1<z<2.75 and .15<s<.85:
            if abs(abs(s-.5)-abs((z*1.8)%1-.5)*.74)<.06:
                return INK
        if face=='south' and .21<s<.79 and .45<t<.78 and t%.09<.047:
            return prism(t+.52*s)
        if cube.size[1]==.3:lum-=14
        return 225+lum,223+lum,228+lum
    if m=='p_baseplate':
        return 212+lum,217+lum,226+lum
    if bone=='grip' and side and cube.size[2]==1.4:
        if .15<s<.85 and .695<t<.86 and (t-.695)%.06<.04:
            return prism(s*.67+t*.46)
        if .1<s<.58 and .12<t<.49 and t%.073<.027:
            return (17,19,23)
        if .7<s<.95 and .08<t<.32 and abs(abs(s-.825)+abs(t-.2)-.088)<.015:
            return (189,191,196)
    if m in ('p_controls','p_accent','p_frame','p_magazine'):
        k=lum+(39 if bone=='grip' else 30)
        return k,k+3,k+8
    return None


def phase_map(name):
    """One phase lookup per lacquered texel instead of storing full-size animation frames."""
    folder = skins.TEXTURES / 'pearl'
    base = np.asarray(Image.open(folder / f'{name}.png'))
    model = skins.build.load(skins.icons.HERE / "guns" / f"{name}.py")
    scale = base.shape[1] // model._pack()[0]
    out = np.zeros(base.shape[:2], dtype=np.uint8)
    for bone in model.bones.values():
        for cube in bone.cubes:
            if cube.skin or (name == 'deagle' and cube.material not in METAL):
                continue
            for face,rect in cube.uv.items():
                u,v,w,h = (n*scale for n in rect)
                t,s = np.mgrid[0:h,0:w]
                s,t = (s+.5)/w,(t+.5)/h
                f = {'east':1-s,'west':s,'south':1,'north':0,'up':t,'down':1-t}[face]
                z = cube.origin[2] + cube.size[2]*f
                y = cube.origin[1] + cube.size[1]*(1-t)
                phase = (z+.51*y+.19*s)/(7 if name=='usp' else 9 if name=='deagle' else 17)
                out[v:v+h,u:u+w] = 1 + ((phase%1)*254).astype(np.uint8)
    out[base[:,:,:3].mean(axis=2)<165] = 0
    Image.fromarray(out).convert('RGBA').save(folder / f'{name}_phase.png')


if __name__ == '__main__':
    skins.export('deagle','pearl',paint,SCALE)
    phase_map('deagle')
    skins.export('usp','pearl',usp,64)
    phase_map('usp')
    if (skins.TEXTURES/'pearl/awm.png').exists():
        phase_map('awm')
