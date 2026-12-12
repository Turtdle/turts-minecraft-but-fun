"""
Gunsmith Table blueprints: what each gun and attachment takes to make, laid out on the table's 18 x 18
grid. A blueprint is the item seen from its right side (muzzle to the right), drawn with one material per
cell from its model (tools/modelgen). A gun's metal is steel: steel ingots for the barrel, receiver, slide
and bolt, steel nuggets for small parts; polymer and rubber are leather, wood is planks, glass glass panes,
brass copper.
Bigger guns take more: the drawing's length grows with the square root of the gun's real length, from 6
cells for a compact pistol to the full 18 for the M2A1 (attachments the same, at least 3 cells).

    python tools/datagen/gunsmithing.py            # writes the blueprints + a preview sheet
    python tools/datagen/gunsmithing.py m4 awm     # prints these (no files written)

Output: src/main/resources/data/turtsarmory/gunsmithing/blueprints.json (read by the game from the jar,
gun.GunsmithingRecipes: guns by their model id, attachments by their id) and
tools/modelgen/previews/gunsmithing.sheet.png.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "modelgen"))
import armorygen as ag  # noqa: E402
import attachments as at  # noqa: E402
import build  # noqa: E402
import icons  # noqa: E402
import item_icons  # noqa: E402

N = 18                       # the grid is N x N
LONGEST = 49.5               # model units: the M2A1, which fills the grid
MIN_GUN, MIN_ATTACHMENT = 6, 3
COVER = 0.3                  # a part fills a cell when it covers this share of it
OUT = ROOT / "src/main/resources/data/turtsarmory/gunsmithing/blueprints.json"
SHEET = ROOT / "tools/modelgen/previews/gunsmithing.sheet.png"

# blueprint letter -> ingredient ("#..." = any item of that tag)
KEY = {
    "S": "turtsarmory:steel_ingot",
    "s": "turtsarmory:steel_nugget",
    "L": "minecraft:leather",
    "P": "#minecraft:planks",
    "G": "minecraft:glass_pane",
    "C": "minecraft:copper_ingot",
}
# words in a material's name -> letter (first match wins); grey metal not named here goes by its bone
BY_NAME = [
    (("wood", "walnut"), "P"),
    (("glass", "lens", "smoke"), "G"),
    (("brass", "copper", "round", "shell"), "C"),
    (("barrel", "bore", "flute"), "S"),
    (("rubber", "poly", "furniture", "stock", "grip", "fde", "coyote", "green", "tan", "canvas", "pouch", "web",
      "fiberglass", "cheek", "pad", "drum", "skeleton", "spas_shield"), "L"),
]
# bones whose metal is structural (steel ingots); other metal is small parts (steel nuggets)
STRUCTURAL = ("receiver", "upper", "lower", "frame", "slide", "bolt", "action", "cylinder", "chassis", "handguard",
              "stock", "op_rod", "pump", "feed_cover", "body", "tube", "housing", "shroud")


def letter(model, material: str, bone: str) -> str:
    name = material.lower()
    if bone.startswith(("barrel", "muzzle")) and "rubber" not in name:
        return "S"
    for words, ch in BY_NAME:
        if any(w in name for w in words):
            return ch
    rgb = model.materials.get(material, ((128, 128, 128),))[0]
    r, g, b = rgb
    if max(rgb) - min(rgb) > 40:            # a coloured finish: polymer furniture
        return "L"
    return "S" if bone.startswith(STRUCTURAL) else "s"


def side_view(model, hidden=()) -> list:
    """(depth, material, bone, corners) of every face seen from the right side, far to near; +x = muzzle."""
    d = (-1.0, 0.0, 0.0)
    right = ag._norm(ag._cross(d, (0, 1, 0)))
    up = ag._cross(right, d)
    skip = model.hidden_closure(hidden)
    faces = []
    for b, c, _f, pts in model.world_faces(None, hidden):
        if b.name in ag.ARM_BONES or b.name in skip:
            continue
        n = ag._norm(ag._cross(tuple(pts[1][i] - pts[0][i] for i in range(3)), tuple(pts[2][i] - pts[0][i] for i in range(3))))
        if ag._dot(n, d) >= -1e-6:
            continue
        faces.append((sum(ag._dot(p, d) for p in pts) / 4, c.material, b.name, [(ag._dot(p, right), ag._dot(p, up)) for p in pts]))
    faces.sort(key=lambda q: -q[0])
    return faces


def blueprint(model, hidden=(), min_cells=MIN_GUN) -> list:
    faces = side_view(model, hidden)
    xs = [p[0] for f in faces for p in f[3]]
    ys = [p[1] for f in faces for p in f[3]]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    length = min(N, max(min_cells, round(N * math.sqrt(max(w, h) / LONGEST))))
    k = length / max(w, h)                                     # cells per model unit
    ox = (N - w * k) / 2 - min(xs) * k
    oy = (N - h * k) / 2 + max(ys) * k
    grid = [["."] * N for _ in range(N)]
    for _depth, mat, bone, q in faces:                         # nearer faces paint over
        sx = [ox + x * k for x, _ in q]
        sy = [oy - y * k for _, y in q]
        x0, x1, y0, y1 = min(sx), max(sx), min(sy), max(sy)
        for gy in range(max(0, math.floor(y0)), min(N, math.ceil(y1))):
            for gx in range(max(0, math.floor(x0)), min(N, math.ceil(x1))):
                # the share of the cell this face covers: thin parts (a barrel narrower than a cell) still
                # count, specks don't
                cover = max(0.0, min(x1, gx + 1) - max(x0, gx)) * max(0.0, min(y1, gy + 1) - max(y0, gy))
                if cover >= COVER:
                    grid[gy][gx] = letter(model, mat, bone)
    return ["".join(r) for r in grid]


def gun_blueprints() -> dict:
    defaults = item_icons.default_attachments()
    out = {}
    for f in sorted((ROOT / "tools/modelgen/guns").glob("*.py")):
        if f.stem.startswith(("drone", "grenade", "laser")):
            continue
        m = build.load(f)
        out[f.stem] = blueprint(m, item_icons.hidden_bones(m, defaults.get(f.stem, {})))
    return out


def attachment_blueprints() -> dict:
    out = {}
    for att in icons.IDS:
        m = ag.Model("bp_" + att)
        getattr(at, "add_" + att)(m, "root", (0, 0, 0))
        out[att] = blueprint(m, min_cells=MIN_ATTACHMENT)
    return out


def cost(rows) -> Counter:
    return Counter(ch for r in rows for ch in r if ch != ".")


def sheet(blueprints: dict, path: Path, cell: int = 6) -> None:
    from PIL import Image, ImageDraw
    colours = {"S": (120, 132, 150), "s": (175, 185, 200), "L": (130, 78, 44),
               "P": (170, 125, 70), "G": (150, 210, 230), "C": (205, 115, 70)}
    per_row = 8
    tile = N * cell + 8
    ids = list(blueprints)
    img = Image.new("RGB", (per_row * tile + 8, math.ceil(len(ids) / per_row) * (tile + 22) + 8), (36, 36, 40))
    d = ImageDraw.Draw(img)
    for i, gid in enumerate(ids):
        x0, y0 = 8 + (i % per_row) * tile, 8 + (i // per_row) * (tile + 22)
        d.text((x0, y0), gid, fill=(230, 230, 230))
        for y, row in enumerate(blueprints[gid]):
            for x, ch in enumerate(row):
                d.rectangle((x0 + x * cell, y0 + 12 + y * cell, x0 + x * cell + cell - 2, y0 + 12 + y * cell + cell - 2),
                            fill=colours.get(ch, (58, 58, 64)))
        c = cost(blueprints[gid])
        d.text((x0, y0 + 13 + N * cell), " ".join(f"{v}{k}" for k, v in c.most_common()), fill=(190, 190, 190))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def main(args):
    guns, atts = gun_blueprints(), attachment_blueprints()
    if args:
        for gid in args:
            rows = guns.get(gid) or atts.get(gid)
            print(gid, dict(cost(rows)))
            print("\n".join(rows))
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = {"size": N, "key": KEY, "guns": guns, "attachments": atts}
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    sheet({**guns, **atts}, SHEET)
    for gid, rows in {**guns, **atts}.items():
        print(f"{gid:22s} {sum(cost(rows).values()):4d} cells  {dict(cost(rows).most_common())}")
    print("wrote", OUT.relative_to(ROOT), "and", SHEET.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
