"""
Steel nugget item texture (16x16), in the steel ingot's palette: three small lumps, lit from the top left.

    python tools/texgen/steel_nugget_texture.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/main/resources/assets/turtsarmory/textures/item/steel_nugget.png"

# the steel ingot's colours, dark to light
PALETTE = {"D": (52, 58, 70), "M": (96, 106, 122), "m": (122, 132, 148), "L": (168, 178, 194), "H": (214, 222, 234)}
ART = [
    "................",
    "................",
    "................",
    "................",
    "......DDD.......",
    ".....DHLmD......",
    "....DHLLmMD.....",
    "....DLLmmMD.DD..",
    ".....DmMMD.DHLD.",
    "......DDD.DLLmMD",
    "....DDD...DLmMMD",
    "...DHLmD...DMMD.",
    "...DLmMD....DD..",
    "....DDD.........",
    "................",
    "................",
]


def main():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(ART):
        for x, ch in enumerate(row):
            if ch in PALETTE:
                img.putpixel((x, y), PALETTE[ch] + (255,))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT)
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
