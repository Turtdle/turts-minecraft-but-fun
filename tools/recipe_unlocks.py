"""Writes the recipe-unlock advancements for Turt's Armory and Turt's Minecraft But Fun, both game versions.

A recipe only shows in the recipe book once the player has unlocked it. Vanilla unlocks each recipe with a hidden
advancement under data/<ns>/advancement/recipes/: "has an ingredient" OR "already has the recipe", rewarding the
recipe. This script writes one such file per crafting, smelting or blasting recipe of both mods.

Which ingredient unlocks it: any of the recipe's ingredients from the mod itself (so the Leviathan Spear appears once
you have its tip, not as soon as you hold a stick); when a recipe uses only vanilla items, any of those (steel appears
once you have an iron ingot). Smithing recipes are skipped: the smithing table has no recipe book.

The two versions differ in one key: the recipe_unlocked trigger takes "recipe" on 1.21.1 and "recipes" on 26.x.
- 1.21.1: <project>/src/main/resources/data/<ns>/advancement/recipes/, from <project>/src/main/resources/.../recipe
- 26.3:   <project>/versions/26.3/src/main/resources/data/<ns>/advancement/recipes/, from the 26.3 recipe copies
  (both 26.3 builds use only their own recipe copies; the Armory's 26.3 build also skips the shared recipe unlocks,
  and Minecraft But Fun's 26.3 build replaces any shared data file that has a 26.3 copy at the same path)

Each output folder is generated: it is emptied and rewritten on every run. Run it after adding, renaming or removing
a recipe:  python tools/recipe_unlocks.py   (from the repository root)
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FUN = ROOT / "minecraft-but-fun"
PROJECTS = [  # (namespace, 1.21.1 resources, 26.3 resources)
    ("turtsarmory", ROOT / "src/main/resources", ROOT / "versions/26.3/src/main/resources"),
    ("turtsfun", FUN / "src/main/resources", FUN / "versions/26.3/src/main/resources"),
]
COOKING = {"minecraft:smelting", "minecraft:blasting", "minecraft:smoking", "minecraft:campfire_cooking"}


def flatten(value):
    """Ingredient ids from either version's format: "id" / "#tag" (26.x), {"item": id} / {"tag": tag} (1.21.1), lists."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [i for v in value for i in flatten(v)]
    if isinstance(value, dict):
        if "item" in value:
            return [value["item"]]
        if "tag" in value:
            return ["#" + value["tag"]]
        if "items" in value:
            return flatten(value["items"])
    raise ValueError(f"unknown ingredient {value!r}")


def ingredients(recipe):
    kind = recipe["type"]
    if kind == "minecraft:crafting_shaped":
        values = list(recipe["key"].values())
    elif kind == "minecraft:crafting_shapeless":
        values = recipe["ingredients"]
    elif kind in COOKING:
        values = [recipe["ingredient"]]
    else:
        return None  # smithing and special recipes have no recipe book entry
    seen = []
    for i in flatten(values):
        if i not in seen:
            seen.append(i)
    return seen


def unlock(ns, recipe_id, triggers, recipe_key):
    criteria, names = {}, []
    for t in triggers:
        name = "has_" + t.lstrip("#").split(":", 1)[1].replace("/", "_")
        while name in criteria:
            name += "_"
        criteria[name] = {"conditions": {"items": [{"items": t}]}, "trigger": "minecraft:inventory_changed"}
        names.append(name)
    criteria["has_the_recipe"] = {"conditions": {recipe_key: recipe_id}, "trigger": "minecraft:recipe_unlocked"}
    return {
        "parent": "minecraft:recipes/root",
        "criteria": criteria,
        "requirements": [["has_the_recipe"] + names],
        "rewards": {"recipes": [recipe_id]},
    }


def generate(ns, resources, recipe_key):
    recipes = resources / "data" / ns / "recipe"
    # A public checkout can contain Armory alone. Leave absent recipe trees untouched.
    if not recipes.is_dir():
        print(f"{ns:12} {recipes.relative_to(ROOT)} missing, skipping")
        return
    out = resources / "data" / ns / "advancement" / "recipes"
    if out.exists():
        shutil.rmtree(out)
    written = skipped = 0
    for path in sorted(recipes.glob("*.json")):
        recipe = json.loads(path.read_text(encoding="utf-8"))
        ings = ingredients(recipe)
        if not ings:
            skipped += 1
            continue
        own = [i for i in ings if i.lstrip("#").startswith(ns + ":")]
        recipe_id = f"{ns}:{path.stem}"
        target = out / recipe.get("category", "misc") / f"{path.stem}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(unlock(ns, recipe_id, own or ings, recipe_key), indent=2) + "\n"
        target.write_text(text, encoding="utf-8", newline="\n")
        written += 1
    print(f"{ns:12} {resources.relative_to(ROOT)}: {written} unlocks ({skipped} recipes without a recipe book entry)")


if __name__ == "__main__":
    for ns, res121, res263 in PROJECTS:
        generate(ns, res121, "recipe")
        generate(ns, res263, "recipes")
