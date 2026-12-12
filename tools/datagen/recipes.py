"""
Every crafting recipe of the mod, in ONE table, written in both recipe formats:

  * Minecraft 1.21.1 (root project):   src/main/resources/data/turtsarmory/recipe/<id>.json
    ingredients as {"item": "<id>"}
  * Minecraft 26.3 (versions/26.3):     versions/26.3/src/main/resources/data/turtsarmory/recipe/<id>.json
    ingredients as plain "<id>" strings

    python tools/datagen/recipes.py

Guns and attachments are not here: they are made at the Gunsmith Table from blueprints
(tools/datagen/gunsmithing.py), and this script deletes any crafting recipe left for them (GUNSMITH_ONLY).
The table itself is 3 steel over 3 leather over 3 planks. Ammo costs follow the calibre: pistol rounds are
cheap, magnum and .50 BMG rounds take more copper and powder. Letters: I iron ingot, B iron block, N iron
nugget, T tripwire hook, D dye, S stick, C copper ingot. An ingredient "#ns:tag" is any item of that tag.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_121 = ROOT / "src/main/resources/data/turtsarmory/recipe"
OUT_263 = ROOT / "versions/26.3/src/main/resources/data/turtsarmory/recipe"

MC = "minecraft:"
I, B, N, T = MC + "iron_ingot", MC + "iron_block", MC + "iron_nugget", MC + "tripwire_hook"
C, G, S, SG = MC + "copper_ingot", MC + "gunpowder", MC + "stick", MC + "spyglass"
BLACK, BROWN = MC + "black_dye", MC + "brown_dye"


def shaped(pattern, key, count=1):
    return ("shaped", pattern, key, count)


def shapeless(ingredients, count=1):
    return ("shapeless", ingredients, None, count)


RECIPES = {
    # ---- block ---------------------------------------------------------------------------------
    "gunsmith_table": shaped(["SSS", "LLL", "PPP"], {"S": "turtsarmory:steel_ingot", "L": MC + "leather",
                                                     "P": "#minecraft:planks"}),

    # ---- steel: an ingot is 9 nuggets (ingots come from the blast furnace, steel_ingot.json) ----
    "steel_nugget": shapeless(["turtsarmory:steel_ingot"], 9),
    "steel_ingot_from_nuggets": shaped(["NNN", "NNN", "NNN"], {"N": "turtsarmory:steel_nugget"}),
    # ---- polymer: glass-filled plastic for grips, stocks, frames and mags (coal or charcoal = the carbon,
    # sand = the glass fibre) -------------------------------------------------------------------------------
    "polymer": shapeless(["#minecraft:coals", MC + "sand"], 4),

    # ---- ammunition (copper = brass case, gunpowder = charge, nuggets = steel / lead) ----------
    "ammo_9x19": shapeless([C, G], 16),
    "ammo_556": shapeless([C, G, N], 8),
    "ammo_68x51": shapeless([C, G, N, N], 8),
    "ammo_762x51": shapeless([C, C, G, G, N, N], 12),
    "ammo_762_m118lr": shapeless([C, C, G, G, MC + "gold_nugget"], 10),
    "ammo_300wm": shapeless([C, G, G, N], 4),
    "ammo_338lm": shapeless([C, C, G, G, G, N], 4),
    "ammo_338nm": shapeless([C, C, G, G, G, MC + "gold_nugget"], 4),
    "ammo_50bmg": shapeless([C, C, G, G, G, I], 2),
    "ammo_12ga_00": shapeless([MC + "paper", MC + "red_dye", G, C, N, N], 6),
    "ammo_762x39": shapeless([C, G, N, N, N], 10),
    "ammo_45acp": shapeless([C, C, G], 16),

    # ---- body armour (armor.Kevlar): F aramid fabric, R Level III rifle plate, P Level IV ceramic plate
    # aramid is woven from string and comes out golden yellow, like real Kevlar; plates are steel over fabric,
    # ceramic plates a fired ceramic face (brick) on a rifle plate's backing
    "aramid_fabric": shapeless([MC + "string"] * 4 + [MC + "yellow_dye"], 2),
    "rifle_plate": shaped(["SS", "FF"], {"S": "turtsarmory:steel_ingot", "F": "turtsarmory:aramid_fabric"}),
    "ceramic_plate": shaped(["KK", "RF"], {"K": MC + "brick", "R": "turtsarmory:rifle_plate",
                                           "F": "turtsarmory:aramid_fabric"}),
    # 1. police: soft armour, all fabric
    "police_vest": shaped(["F F", "FFF", "FFF"], {"F": "turtsarmory:aramid_fabric"}),
    "police_helmet": shaped(["FFF", "F F"], {"F": "turtsarmory:aramid_fabric"}),
    # 2. light military: a carrier with front and back rifle plates; FAST helmet with its NVG mount
    "plate_carrier": shaped(["F F", "RFR", "FFF"], {"F": "turtsarmory:aramid_fabric", "R": "turtsarmory:rifle_plate"}),
    "fast_helmet": shaped(["FNF", "F F"], {"F": "turtsarmory:aramid_fabric", "N": N}),
    # 3. heavy military: ceramic front / back plates, rifle side plates; the ECH a plate-grade shell
    "iotv": shaped(["F F", "PFP", "RFR"], {"F": "turtsarmory:aramid_fabric", "P": "turtsarmory:ceramic_plate",
                                           "R": "turtsarmory:rifle_plate"}),
    "ech_helmet": shaped(["FRF", "F F"], {"F": "turtsarmory:aramid_fabric", "R": "turtsarmory:rifle_plate"}),
    # 4. juggernaut: the bomb suit, ceramic all over; the helmet's visor is glass
    "eod_jacket": shaped(["P P", "PBP", "PPP"], {"P": "turtsarmory:ceramic_plate", "B": B}),
    "eod_trousers": shaped(["PPP", "P P", "P P"], {"P": "turtsarmory:ceramic_plate"}),
    "eod_helmet": shaped(["PPP", "PGP"], {"P": "turtsarmory:ceramic_plate", "G": MC + "glass_pane"}),
}


# recipe id -> its item, where they differ (the recipe id is the item id otherwise)
RESULT = {"steel_ingot_from_nuggets": "steel_ingot"}

# Made only at the Gunsmith Table (gunsmith.GunsmithingRecipes): every gun and attachment. main() deletes
# any crafting recipe file still named after one of them.
GUNSMITH_ONLY = [
    "m17", "glock17", "glock19", "usp", "m9", "apc9", "mpx", "vector", "m4", "m4a1",
    "m16a4", "hk416", "mcx", "famas", "aug", "ak47", "m7", "xm8", "mk17", "m14",
    "mk20", "m110", "m110a1", "m2010", "mk13", "mk21", "mk22", "awm", "m24", "m590",
    "benelli_m4", "m26mass", "spas12", "aa12", "saiga12", "m249", "m250", "m240", "m2a1", "m107",
    "red_dot", "holographic", "acog", "sniper_scope", "suppressor_9mm", "suppressor_556", "suppressor_300", "suppressor_762", "suppressor_338", "compensator_556",
    "compensator_762", "muzzle_brake_50", "vertical_grip", "angled_grip", "bipod", "laser", "stock_ctr", "pmag_40", "anaconda", "deagle",
    "mp5", "scorpion_evo3", "lpvo_m157", "micro_red_dot", "suppressor_68_short", "suppressor_762_short",
]


def ingredient(item, fmt):
    if item.startswith("#"):
        return {"tag": item[1:]} if fmt == "1.21.1" else item
    return {"item": item} if fmt == "1.21.1" else item


def recipe_json(rid, spec, fmt):
    kind, a, key, count = spec
    out = {"type": "minecraft:crafting_" + kind, "category": "equipment"}
    if kind == "shaped":
        used = {ch for row in a for ch in row if ch != " "}
        assert used == set(key), f"{rid}: pattern letters {used} vs key {set(key)}"
        out["pattern"] = a
        out["key"] = {k: ingredient(v, fmt) for k, v in key.items()}
    else:
        out["ingredients"] = [ingredient(v, fmt) for v in a]
    out["result"] = {"id": "turtsarmory:" + RESULT.get(rid, rid), "count": count}
    return out


def check_unique():
    """Two shapeless recipes with the same ingredients, or two shaped ones with the same (or mirrored) grid, conflict."""
    seen = {}
    for rid, (kind, a, key, _) in RECIPES.items():
        if kind == "shapeless":
            sigs = [("shapeless", tuple(sorted(a)))]
        else:
            grid = tuple(tuple(key.get(ch) for ch in row) for row in a)
            sigs = [("shaped", grid), ("shaped", tuple(tuple(reversed(r)) for r in grid))]
        for sig in sigs:
            if sig in seen and seen[sig] != rid:
                raise SystemExit(f"recipe conflict: {rid} and {seen[sig]}")
            seen[sig] = rid


def main():
    check_unique()
    gone = 0
    for fmt, out in (("1.21.1", OUT_121), ("26.3", OUT_263)):
        out.mkdir(parents=True, exist_ok=True)
        for rid, spec in RECIPES.items():
            (out / f"{rid}.json").write_text(json.dumps(recipe_json(rid, spec, fmt), indent=2) + "\n", encoding="utf-8")
        for rid in GUNSMITH_ONLY:
            f = out / f"{rid}.json"
            if f.exists():
                f.unlink()
                gone += 1
    print(f"{len(RECIPES)} recipes x 2 formats; {gone} crafting recipes of Gunsmith Table items removed")


if __name__ == "__main__":
    main()
