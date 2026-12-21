"""Build the local model and playtest gallery from both ports' shared finish catalog."""
from pathlib import Path
import json
from shutil import copyfile
from html import escape

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'minecraft-but-fun/tools/previews/gun-skins'
SHOTS = ROOT/'versions/26.3/runs/autotest/screenshots'
RES = ROOT/'src/main/resources'
LANG = json.loads((RES/'assets/turtsarmory/lang/en_us.json').read_text(encoding='utf8'))
CAT = json.loads((RES/'data/turtsarmory/gun_skins.json').read_text())['skins']
GUNS = {'ak47':'AK-47','awm':'AWM','hk416':'HK416','deagle':'Desert Eagle','usp':'USP45','anaconda':'Colt Anaconda'}


def profile(gun, key, number, path):
    """Project the other side of a painted model, using the same UV scale as its atlas."""
    import gun_skins as skins
    from PIL import Image
    model = skins.build.load(skins.icons.HERE/'guns'/(gun+'.py'))
    width, height = model._pack()
    filename = gun + ('_'+number if number else '') + '.png'
    texture = Image.open(skins.TEXTURES/key/filename).convert('RGBA')
    scale = texture.width // width
    assert texture.size == (width*scale, height*scale)
    for bone in model.bones.values():
        for cube in bone.cubes:
            if not cube.skin:
                cube.uv = {face: tuple(coord*scale for coord in rect) for face,rect in cube.uv.items()}
    hidden = skins.icons.hidden_bones(model, skins.icons.default_attachments().get(gun,{}))
    skins.preview(model, texture, hidden, path, direction=(1.,-.05,-.03))


def card(gun, key, version='', num=''):
    title = LANG['skin.turtsarmory.'+key]
    if version:
        title += ' &middot; '+LANG['skin.turtsarmory.'+version]+' #'+num
    stem = key+('_'+version if version else '')+'-'+gun
    command = ('/gunskin '+('printstream' if key=='pearl' else key)+' '+num).strip()
    preview = stem+'.png'
    if version or gun == 'deagle' or key == 'wildfire' or (gun == 'usp' and key == 'pearl'):
        profile(gun, key, num, OUT/(stem+'-profile.png'))
    if gun == 'usp':
        preview=stem+'-profile.png'
    assert (OUT/preview).is_file(),preview
    buttons = ''
    for label,variant in [('Model',preview),('Alternate',stem+'-profile.png' if gun!='usp' else stem+'.png')]:
        if (OUT/variant).is_file():
            buttons += f'<button data-pic="{variant}">{label}</button>'
    if gun == 'usp':
        for label, filename in [('Suppressor', stem+'-suppressed.png'), ('Fitted in hand', 'autotest_skin_'+key+'_usp_suppressed.png'),
                                ('Fitted side', 'autotest_skin_'+key+'_usp_suppressed_side.png')]:
            if filename.startswith('autotest_') and (SHOTS/filename).exists():
                copyfile(SHOTS/filename, OUT/filename)
            if (OUT/filename).exists():
                buttons += f'<button data-pic="{filename}">{label}</button>'
    for label,suffix in [('In hand',''),('Side','_side')]:
        if version and suffix:
            continue
        shot = 'case_'+version if version else key+'_'+gun
        filename = 'autotest_skin_'+shot+suffix+'.png'
        if (SHOTS/filename).is_file():
            copyfile(SHOTS/filename, OUT/filename)
            buttons += f'<button data-pic="{filename}">{label}</button>'
    return f'''<article data-gun="{gun}"><header><span>{GUNS[gun]}</span><h2>{title}</h2></header>
<a href="{preview}" target="_blank"><img loading="lazy" src="{preview}" alt="{GUNS[gun]} {title}"></a>
<section>{buttons}</section><code title="Click to select">{escape(command)}</code></article>'''


def build():
    buttons = '<button class="on" data-filter="all">All</button>'
    cards = ''
    count = 0
    for gun, label in GUNS.items():
        buttons += f'<button data-filter="{gun}">{label}</button>'
        for key, spec in CAT.items():
            if gun not in spec['guns']:
                continue
            cards += card(gun,key)
            count += 1
            if key == 'case_hardened':
                cards += card(gun,key,'blue','661') + card(gun,key,'gold','420')
    html = """<!doctype html><html lang=en><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sol Enclave &middot; Gun finishes</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1560px;padding:clamp(14px,4vw,56px);background:#0d1016;color:#f3f3ee;font:16px/1.45 system-ui}
h1,h2{margin:0;letter-spacing:-.035em;line-height:1.2}h1{font-size:clamp(32px,5vw,60px)}h2{font-size:21px}
header{padding:18px 20px 8px}span{color:#f1c373;font:600 12px monospace;letter-spacing:.12em;text-transform:uppercase}
p{max-width:66ch;color:#b3bccb}nav,section{display:flex;flex-wrap:wrap;gap:6px}nav{margin:24px 0}
button{padding:8px 14px;background:#252c38;color:#e7ecf4;border:none;border-radius:6px;font:inherit;cursor:pointer}
button:hover,button:focus-visible,.on{background:#f1c373;color:#161a22}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:16px}
article{background:#161a22;border:1px solid #2b303c;border-radius:12px;overflow:hidden}
img{width:100%;aspect-ratio:1.85;object-fit:contain;display:block}
section{padding:12px}section button{font-size:13px;padding:7px 10px}
code{font:14px monospace;padding:14px;display:block;cursor:text;user-select:all;border-top:1px solid #2b303c;color:#aec7eb}
</style><body><span>Sol Enclave &nbsp; / &nbsp; Military base</span><h1>Gun finishes</h1>
<p>Hold the matching gun and run the command below its picture with cheats enabled. Use <b>/gunskin clear</b> to restore the original finish. Click a picture for full size.</p>
<p>Case Hardened rolls a number from 1 to 1,000. Blue and Gold Gems each have a 1% chance. Printstream shimmers in game.</p>
""" + f'<nav>{buttons}</nav><main>{cards}</main>' + """
<script>
document.querySelectorAll('article').forEach(card=>card.querySelector('button').classList.add('on'))
document.addEventListener('click',({target:b})=>{
 if(!b.matches('button'))return
 b.parentNode.querySelectorAll('button').forEach(el=>el.classList.toggle('on',el===b))
 if(b.dataset.filter)document.querySelectorAll('article').forEach(a=>a.hidden=b.dataset.filter!=='all'&&b.dataset.filter!==a.dataset.gun)
 if(b.dataset.pic){let a=b.closest('article');a.querySelector('img').src=a.querySelector('a').href=b.dataset.pic}
})
</script></body></html>"""
    (OUT/'index.html').write_text(html,encoding='utf8',newline='\n')
    print(count,'finishes, plus gem examples')


if __name__ == '__main__':
    build()
