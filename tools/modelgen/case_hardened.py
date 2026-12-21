"""Bake the fixed AK materials and a UV + lighting map for the user's Case Hardened template."""
import json
from math import sin
import numpy as np
from PIL import Image
import gun_skins as skins

OUT = skins.TEXTURES/'case_hardened'
SCALE = 16


def surface(bone,cube,face,i,j,w,h,base):
    material = cube.material
    u,v = (i+.5)/w,(j+.5)/h
    if face == 'east':
        u = 1-u
    edge = min(i,j,w-1-i,h-1-j)
    if material.startswith('ak_wood'):
        f = v + .053*sin(u*6.1+v*5)+.021*sin(u*13+v*4.2)
        variation = int(9*sin(f*84)+5*sin(f*120)+11*sin(f*29) + (i*19^j*73)%6)
        variation += (20 if edge==0 else 0) - (24 if material.endswith('dark') else 0)
        return 137+variation,71+int(.75*variation),47+int(.55*variation)
    if material == 'bolt_steel':
        k = 36 if edge == 0 else 0
        return 158+k,125+k,75+k
    if not plated(bone,material):
        return None
    return (38,36,40)


def plated(bone,material):
    return material in ('ak_steel','ak_cover','mag_steel') or (
        bone in ('front_sight', 'magazine_default', 'receiver') and material=='phosphate')


def coordinates(bone,cube,face,i,j,w,h,base):
    if not plated(bone,cube.material):
        return (0,0,0)
    s,t = (i+.5)/w,(j+.5)/h
    x,y,z = cube.origin
    dx,dy,dz = cube.size
    if face in ('west','east'):
        z += dz*(1-s if face=='east' else s)
        y += dy*(1-t)
    elif face in ('up','down'):
        z += dz*(t if face=='up' else 1-t)
        y += dy + dx*(.5-s)
    else:
        z += (dz if face=='south' else 0) + dx*(.5-s)
        y += dy*(1-t)
    # Fold the pattern around the body. Warm edge highlights break up flat panels.
    edge = min(i,j,w-1-i,h-1-j)
    light = 119+int(24*sin(4.6*y+z*.21)+10*sin(y*9.5))+((i*71^j*53)%9)
    light += 44 if edge==0 else -17 if edge==1 else 0
    if cube.material=='phosphate':
        light -= 28
    return round((z+5)*15+33)%256,round((9-y)*16)%256,light


def render(base,uv,template,num):
    data = np.asarray(base).copy()
    r,c = np.where(uv[:,:,2]!=0)
    u,v,light = uv[r,c,:3].astype(int).T
    rgb = template[(v+num*113+num//640*83)%len(template),(u+num*47)%template.shape[1],:3].astype(int)
    R,G,B = rgb.T
    rgb = np.stack((R+(R-G)//2,G,B+(B-G)//2),axis=1)
    data[r,c,:3] = np.clip(rgb*light[:,None]//145,0,255)
    return Image.fromarray(data)


def gem_surface(model,base,template,num,blue):
    """Anchor oxide deposits to the assembled AK. Preserve bare brass around blue patches.
    The user's sheet supplies the fine heat pattern, the numbered placement and the grain.
    """
    data = np.asarray(base).copy()
    rng = np.random.default_rng(num)
    dz,dy = (0.,0.) if num in (661,420) else rng.uniform([-.7,-.35],[.7,.35])
    def band(x,w):
        return np.exp(-np.square(x/w))
    def fade(t):
        return np.clip(t,0,1)
    for bone in model.bones.values():
        for cube in bone.cubes:
            mat = cube.material
            if cube.skin or mat not in ('ak_steel','ak_cover','ak_wood','ak_wood_dark','mag_steel',
                                        'barrel_steel','bolt_steel','butt_steel','phosphate'):
                continue
            if bone.name.startswith(('att_','side_mount_')):
                continue
            for face,(x0,y0,w,h) in cube.uv.items():
                j,i = np.mgrid[:h,:w]
                u,t = (i+.5)/w,(j+.5)/h
                x,y,z = cube.origin
                sx,sy,sz = cube.size
                side = face in ('east','west')
                if side:
                    z += sz*(1-u if face=='east' else u)
                    y += sy*(1-t)
                elif face in ('up','down'):
                    z += sz*(t if face=='up' else 1-t)
                    y += (sy if face=='up' else 0)+sx*(.5-u)
                else:
                    z += (sz if face=='south' else 0)+sx*(.5-u)
                    y += sy*(1-t)
                if cube.rotation[0]:
                    _,py,pz = cube.pivot
                    a = np.deg2rad(cube.rotation[0])
                    y,z = py+(y-py)*np.cos(a)-(z-pz)*np.sin(a), pz+(z-pz)*np.cos(a)+(y-py)*np.sin(a)
                edge = np.minimum(np.minimum(i,w-1-i),np.minimum(j,h-1-j))
                speck = rng.normal(0,4,u.shape)
                if mat.startswith('ak_wood'):
                    # Continuous sapwood ribbons over both wedges of the stock.
                    f = y+.125*np.sin(z*2+y*1.5)+.064*np.sin(z*3.4+y)
                    if bone.name=='stock':
                        f += .22*z
                    else:
                        f = y+.03*np.sin(z*1.6+y*4)
                    shade = 21*np.sin(f*6)+45*band(np.sin(f*4.7),.28)+9*np.sin(f*54)+speck
                    shade += 18*np.sin((1-t)*3.14)-20+31*band(y-5.64,.31)
                    if bone.name == 'grip':
                        rgb = [143,78,69]+(.22*shade+speck-20*band(u-.08,.12)+18*band(u-.9,.13))[...,None]
                    else:
                        rgb = [162,93,63]+shade[...,None]*[1,.82,.73]
                else:
                    # Project the same continuous template over the barrel, receiver and curved mag.
                    row = ((-y*21).astype(int)+num*113+num//640*83)%len(template)
                    col = ((z*21).astype(int)+num*47)%template.shape[1]
                    r,g,b = template[row,col,:3].astype(float).transpose(2,0,1)
                    heat = np.clip((b-r-20)/105,-1,1)
                    texture = (r+g+b-427)*.095
                    Z,Y = z-dz,y-dy
                    def patch(a,b,w,h):
                        return band(Z-a,w)*band(Y-b,h)
                    # Blue gems retain broad pale areas of nickel along the lower edge.
                    cover = fade((y-5.43)*3.6)
                    mag = bone.name=='magazine_default'
                    if blue:
                        if mag:
                            field = .42+.57*heat-.68*patch(-4.1,2.9,.55,.75)-.75*patch(-3.4,.86,.44,.77)
                        elif bone.name in ('receiver','stock','charging_handle','bolt','rear_sight'):
                            lower = -.76+1.6*patch(-2.86,4.85,.98,1.04)+1.12*patch(-.28,5.1,1.7,.44)
                            lower += .47*heat+.4*patch(1.62,5.47,.42,.62)
                            upper = .88+.32*heat-1.45*patch(2.47,6.15,.38,1.08)-1.14*fade((Z-2.92)*2.1)
                            field = lower*(1-cover)+upper*cover
                            if bone.name=="stock":
                                field = .82*heat+.48*np.sin(y*4)
                        else:
                            field = -.23+.81*heat+.62*np.sin(3*Z-1.7*Y)
                    else:
                        if mag:
                            field = -.93+.37*heat+1.46*patch(-3.72,1.56,.39,.43)+1.4*patch(-4.21,-.14,.88,.42)
                        elif bone.name in ('receiver','stock','charging_handle','bolt','rear_sight'):
                            field = -.98+.35*heat+1.64*patch(-2.1,6.22,.64,.44)+1.5*patch(.19,4.98,.78,.34)
                            field += 1.21*patch(-4.13,5.77,.52,.6)+1.9*fade((Z-10.12)*1.7)
                        else:
                            field = -.28+.79*heat+.62*np.sin(3*Z-1.7*Y)
                    field += speck*.018
                    # Straw, bronze, violet, blue and cyan as the temper changes.
                    stops = [-1.28,-.72,-.32,-.14,.06,.26,.58,1.07]
                    colors = [(208,202,172),(208,183,110),(169,115,56),(116,66,59),(87,58,116),
                              (64,90,162),(73,154,200),(133,201,228)]
                    rgb = np.stack([np.interp(field,stops,c) for c in zip(*colors)],axis=-1)
                    # Mirror highlights follow the rolled cover, raised details and barrel.
                    gloss = .73*band(y-6.55,.105)+.16*band(y-5.77,.055)
                    gloss += .2*band(y-6.96,.29)
                    shade = speck+texture+7*np.sin(y*5.85)+7*np.sin(z*1.64)
                    if bone.name in ('barrel','muzzle_default','front_sight'):
                        gloss += .9*band(y-5.67,.1)+.7*band(y-6.64,.1)
                        shade -= 21
                    if mag:
                        shade -= 44 if blue else 18
                        if side:
                            # The outer seam follows all five magazine wedges.
                            rail = 1-t
                            gloss += .65*band(rail-.14,.03)
                            shade += 66*((rail<.16)&(np.cos(np.hypot(y-4.4,z+2.9)*17)>.81))
                    elif mat=='phosphate':
                        shade -= 22
                    if mat=='bolt_steel':
                        gloss += .62*band(t-.21,.15)
                    shade += 20*(edge==0)-8*(edge==1)
                    rgb = rgb+shade[...,None]
                    rgb += (255.-rgb)*fade(gloss)[...,None]
                data[y0:y0+h,x0:x0+w,:3] = np.clip(rgb,0,255).astype(np.uint8)
    # Keep these 20 static patterns compact, without loading any unused one at runtime.
    img = Image.fromarray(data)
    indexed = img.convert('RGB').quantize(255,dither=Image.Dither.NONE)
    indexed.putpalette(indexed.getpalette()+[0,0,0])
    indexed.paste(255,mask=img.getchannel('A').point(lambda a: 255-a))
    indexed.info['transparency'] = 255
    return indexed

if __name__=='__main__':
    spec = json.loads((skins.icons.ROOT/'src/main/resources/data/turtsarmory/gun_skins.json').read_text())['skins']['case_hardened']
    model,base = skins.bake('ak47',surface,SCALE)
    _,mask = skins.bake('ak47',coordinates,SCALE)
    mask.save(OUT/'mapping.png')
    template = np.asarray(Image.open(OUT/'pattern.png'))
    hidden = skins.icons.hidden_bones(model,skins.icons.default_attachments().get('ak47',{}))
    # Static gem file names must always track the rolls in the gameplay catalog.
    for number in [1]+spec['blue']+spec['gold']:
        kind = ''
        if number == 1:
            texture = render(base,np.asarray(mask),template,number)
        else:
            variant = gem_surface(model,base,template,number,number in spec['blue'])
            variant.save(OUT/f'ak47_{number}.png')
            if number not in (661,420):
                continue
            texture = variant.convert('RGBA')
            kind = '_blue' if number==661 else '_gold'
        if not kind:
            texture.save(OUT/'ak47.png')
        directory = 'skins/case_hardened'+kind
        skins.icons.export_geometry('ak47',model=model,directory=skins.icons.GEOMETRY/directory,texture=texture)
        path = skins.icons.OUT/directory/'ak47.png'
        path.parent.mkdir(exist_ok=True,parents=True)
        view = skins.icons.VIEWS['gun']
        faces = skins.sprite.project(model,view,hidden=hidden,texture=texture)
        skins.sprite.rasterize(faces,skins.icons.SIZE,8,view.margin).save(path)
        skins.PREVIEWS.mkdir(exist_ok=True,parents=True)
        skins.preview(model,texture,hidden,skins.PREVIEWS/f'case_hardened{kind}-ak47.png')
