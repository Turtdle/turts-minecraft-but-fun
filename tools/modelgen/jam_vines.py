"""Fit the Jam Gun vines to each exported model. Run after exporting gun geometry."""
from pathlib import Path
import json

ASSETS = Path(__file__).resolve().parents[2] / 'src/main/resources/assets/turtsarmory'
FAMILIES = {
    'pistol': 'glock17 glock19 m17 m9 usp deagle',
    'revolver': 'anaconda',
    'compact': 'mp5 mpx vector apc9 scorpion_evo3',
    'rifle': 'ak47 hk416 m16a4 m4 m7 mcx mk17 xm8',
    'bullpup': 'aug famas',
    'shotgun': 'benelli_m4 m590 spas12 m26mass',
    'drum': 'aa12 saiga12',
    'belt': 'm249 m240 m250 m2a1',
    'marksman': 'm14 m110 m110a1 mk20',
    'sniper': 'awm m107 m2010 m24 mk13 mk21 mk22',
}
TYPES = {name: kind for kind, names in FAMILIES.items() for name in names.split()}
CORE = {'receiver','slide','cylinder','handguard','barrel','pump','muzzle_default','feed_cover','bolt'}

def cross_section(boxes, z):
    # Only wrap the body. Keep clear of hands, removable magazines and the sight picture.
    spans = [(o, s) for o, s in boxes if o[2]-.08 <= z <= o[2]+s[2]+.08]
    if not spans:
        return None
    w = min(2.2, max(min(-o[0],o[0]+s[0]) for o,s in spans))
    bottom = max(3.25,min(o[1] for o,s in spans))
    top = min(7.8,max(o[1]+s[1] for o,s in spans))
    if bottom >= top:
        return None
    return [round(v,3) for v in (z,(top+bottom)/2,max(.4,w),(top-bottom)/2)]

def fit(name, bones):
    kind = TYPES[name]
    rear = {'bullpup':6.35,'pistol':2.15,'revolver':1.55}.get(kind,1.65)
    if name == 'm2a1':
        rear = -.35
    tip = bones['muzzle_flash']['pivot'][2]+.39
    boxes = [(c['origin'], c['size']) for key,b in bones.items() if key in CORE
             for c in b.get('cubes',[]) if c['size'][2] >= .25 and c['size'][0] >= .45
             and c['origin'][0] < 0 < c['origin'][0]+c['size'][0] and c['origin'][1] < 7.5]
    n = round((rear-tip)*2)
    stations = [row for i in range(n+1) if (row:=cross_section(boxes,rear+(tip-rear)*i/n))]
    assert len(stations)>=6 and stations[-1][0]-tip < 1.55, (name, stations[-1])
    focus = next((bones[key]['pivot'][2] for key in ('pump','cylinder','feed_cover','magazine','bolt_handle')
                  if key in bones), (rear+tip)/2)
    return dict(family=kind,focus=focus,stations=stations)

def main():
    models = {}
    for f in sorted((ASSETS/'geo/item').glob('*.geo.json')):
        bones = {b['name']:b for b in json.loads(f.read_text())['minecraft:geometry'][0]['bones']}
        if 'muzzle_flash' in bones:
            name = f.name.removesuffix('.geo.json')
            assert bones['root']['pivot']==[0,0,0]
            models[name] = fit(name,bones)
    assert models.keys()==TYPES.keys(), models.keys()^TYPES.keys()
    lines = [f'  "{k}": '+json.dumps(v,separators=(',',':')) for k,v in models.items()]
    (ASSETS/'jam_shapes.json').write_text('{\n'+',\n'.join(lines)+'\n}\n',newline='\n')
    print(f'{len(models)} model profiles in {len(FAMILIES)} families')

if __name__ == '__main__':
    main()
