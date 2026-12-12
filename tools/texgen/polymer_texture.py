"""
Polymer item texture (16x16): a heap of black glass-filled nylon pellets, the stuff gun frames, grips and
magazines are moulded from.

    python tools/texgen/polymer_texture.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/main/resources/assets/turtsarmory/textures/item/polymer.png"

# outline, dark, mid, light, highlight: a slightly blue-black plastic
PALETTE = {"O": (16, 16, 19), "D": (34, 34, 39), "M": (52, 53, 60), "L": (78, 80, 90), "H": (124, 127, 140)}
PELLET = ["OOO.", "OHLO", "OMDO", "OOO."]          # 4x4, lit from the top left
SPOTS = [(5, 2), (9, 3), (3, 6), (7, 6), (11, 7), (5, 10), (9, 10)]   # top-left corner of each pellet


def main():
    grid = [[None] * 16 for _ in range(16)]
    for sx, sy in SPOTS:                         # later pellets lie on top of earlier ones
        for y, row in enumerate(PELLET):
            for x, ch in enumerate(row):
                if ch != "." and 0 <= sx + x < 16 and 0 <= sy + y < 16:
                    grid[sy + y][sx + x] = ch
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            if grid[y][x]:
                img.putpixel((x, y), PALETTE[grid[y][x]] + (255,))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT)
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
