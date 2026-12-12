"""
Gunsmith Table blueprints: what each gun and attachment takes to make, laid out on the table's 18 x 18
grid. A blueprint is the item seen from its right side (muzzle to the right), drawn with one material per
cell from its model (tools/modelgen), by what each material is called (never its colour: tan and green
finishes are mostly metal). Metal is steel: steel ingots for the barrel, receiver, slide and bolt, steel
nuggets for small parts. Hard plastic (grips, stocks, polymer frames and magazines) is polymer, rubber pads
are leather, wood is planks, glass glass panes, brass copper. Thin parts (barrels, struts) keep one unbroken
row of cells.
Ammo of every kind is one shared blueprint: redstone, a plant and copper make 8 rounds (no gunpowder).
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
    "Y": "turtsarmory:polymer",         # hard plastic
    "P": "#minecraft:planks",
    "G": "minecraft:glass_pane",
    "C": "minecraft:copper_ingot",
    "F": "#turtsarmory:plants",          # any plant (data/turtsarmory/tags/item/plants.json)
    "R": "minecraft:redstone",
}
# how the table names a cell that takes any of several items
LABELS = {"P": "Any planks", "F": "Any plant"}
# Every kind of ammo is the same: a cartridge drawn primer to tip, redstone (primer), a plant (the powder), copper
# (case and bullet), and it makes AMMO_COUNT rounds at once.
AMMO_COUNT = 8
AMMO_ROW = "RFC"
# What a part is made of goes by its material's NAME, never its colour: tan, coyote and OD-green finishes are
# mostly painted or anodised metal (a SCAR's upper, an M2010's chassis). Words -> letter, first match wins;
# anything not named here is metal.
BY_NAME = [
    (("wood", "walnut"), "P"),
    (("rubber", "pad", "cheek_pad", "canvas", "pouch", "sling", "strap"), "L"),     # soft goods
    (("poly", "furniture", "grip_mat", "grip_black", "stock_mat", "fiberglass", "drum", "smoke", "mag_fde",
      "mag_tan", "sg_mag", "hs_", "spas_shield"), "Y"),                               # hard plastic / composite
    (("glass", "lens"), "G"),
    (("brass", "copper", "round", "shell"), "C"),
    (("mark", "red", "white", "orange"), "s"),       # paint marks and dots: a speck of the part they're on
]
# per gun: materials whose name doesn't say what they are (pistol frames, a few coloured stocks)
OVERRIDES = {
    "glock17": {"p_frame": "Y"}, "glock19": {"p_frame": "Y"}, "m17": {"p_frame": "Y"}, "usp": {"p_frame": "Y"},
    "mk17": {"lower": "Y"}, "mk20": {"lower": "Y"},                    # SCAR: polymer lower under an alloy upper
    "awm": {"aw_green": "Y", "aw_green_dark": "Y"},                     # AI stock sides
    "aug": {"aug_green": "Y", "aug_green_dark": "Y"},                   # the AUG's whole stock is polymer
}
# bones whose metal is structural (steel ingots); other metal is small parts (steel nuggets)
STRUCTURAL = ("receiver", "upper", "lower", "frame", "slide", "bolt", "action", "cylinder", "chassis", "handguard",
              "stock", "op_rod", "pump", "feed_cover", "body", "tube", "housing", "shroud", "grip")


def letter(model, material: str, bone: str, gun: str = "") -> str:
    name = material.lower()
    if material in OVERRIDES.get(gun, {}):
        return OVERRIDES[gun][material]
    for words, ch in BY_NAME:
        if any(w in name for w in words) and not (ch == "G" and "fiberglass" in name):
            return ch
    if bone.startswith(("barrel", "muzzle")):
        return "S"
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


def blueprint(model, hidden=(), min_cells=MIN_GUN, gun: str = "") -> list:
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
        # a part thinner than a cell but at least a cell long (a barrel, a stock strut) takes the whole row /
        # column its middle runs along, so it stays one unbroken line; specks smaller than a cell both ways don't
        if y1 - y0 < 1 <= x1 - x0:
            y0 = math.floor((y0 + y1) / 2)
            y1 = y0 + 1
        elif x1 - x0 < 1 <= y1 - y0:
            x0 = math.floor((x0 + x1) / 2)
            x1 = x0 + 1
        for gy in range(max(0, math.floor(y0)), min(N, math.ceil(y1))):
            for gx in range(max(0, math.floor(x0)), min(N, math.ceil(x1))):
                # the share of the cell this face covers
                cover = max(0.0, min(x1, gx + 1) - max(x0, gx)) * max(0.0, min(y1, gy + 1) - max(y0, gy))
                if cover >= COVER:
                    grid[gy][gx] = letter(model, mat, bone, gun)
    return ["".join(r) for r in grid]


def gun_blueprints() -> dict:
    defaults = item_icons.default_attachments()
    out = {}
    for f in sorted((ROOT / "tools/modelgen/guns").glob("*.py")):
        if f.stem.startswith(("drone", "grenade", "laser")):
            continue
        m = build.load(f)
        out[f.stem] = blueprint(m, item_icons.hidden_bones(m, defaults.get(f.stem, {})), gun=f.stem)
    return out


def attachment_blueprints() -> dict:
    out = {}
    for att in icons.IDS:
        m = ag.Model("bp_" + att)
        getattr(at, "add_" + att)(m, "root", (0, 0, 0))
        out[att] = blueprint(m, min_cells=MIN_ATTACHMENT)
    return out


def ammo_blueprint() -> list:
    rows = [["."] * N for _ in range(N)]
    x0 = (N - len(AMMO_ROW)) // 2
    for i, ch in enumerate(AMMO_ROW):
        rows[N // 2][x0 + i] = ch
    return ["".join(r) for r in rows]


def cost(rows) -> Counter:
    return Counter(ch for r in rows for ch in r if ch != ".")


def sheet(blueprints: dict, path: Path, cell: int = 6) -> None:
    from PIL import Image, ImageDraw
    colours = {"S": (120, 132, 150), "s": (175, 185, 200), "L": (130, 78, 44), "Y": (40, 40, 44),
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
    data = {"size": N, "key": KEY, "labels": LABELS, "guns": guns, "attachments": atts,
            "ammo": {"count": AMMO_COUNT, "rows": ammo_blueprint()}}
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    sheet({**guns, **atts}, SHEET)
    for gid, rows in {**guns, **atts}.items():
        print(f"{gid:22s} {sum(cost(rows).values()):4d} cells  {dict(cost(rows).most_common())}")
    print("wrote", OUT.relative_to(ROOT), "and", SHEET.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
