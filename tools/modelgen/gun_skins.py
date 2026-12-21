"""Procedural gun finishes on the existing model's UVs. Run the individual finish scripts."""
from functools import lru_cache

from PIL import Image

from armorygen import _rotate

import build
import item_icons as icons
import sprite


TEXTURES = icons.ASSETS / "textures" / "item" / "skins"
PREVIEWS = icons.ROOT / "minecraft-but-fun" / "tools" / "previews" / "gun-skins"


def curve(p, q, r, s):
    return [tuple(round((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d)
                  for a, b, c, d in zip(p, q, r, s)) for t in (i / 30 for i in range(31))]


@lru_cache(None)
def side_axes(origin, size, pivot, rotation, east):
    x, y, z = origin
    sx, sy, sz = size
    a = x + sx if east else x
    b = z + sz if east else z
    points = ((a, y+sy, b), (a, y+sy, z if east else z+sz), (a, y, b))
    if any(rotation):
        points = [_rotate(p, pivot, rotation) for p in points]
    (_, y, z), (_, yu, zu), (_, yv, zv) = points
    return (z+16)*32, (8-y)*32, (zu-z)*32, (y-yu)*32, (zv-z)*32, (y-yv)*32


def side_point(cube, face, i, j, w, h):
    """Side projection with (z=0, y=0) at (512,256), for guns without rotated parent bones."""
    x, y, dx, dy, tx, ty = side_axes(cube.origin, cube.size, cube.pivot, cube.rotation, face == "east")
    u, v = (i+.5)/w, (j+.5)/h
    return int(x+u*dx+v*tx), int(y+u*dy+v*ty)


def bake(name, pixel, scale=1):
    """Return a fresh model with scaled UVs and matching RGBA texture.

    pixel(bone_name, cube, face, i, j, width, height, original_rgb) returns an RGB
    tuple or None to preserve that texel. No change to geometry or vanilla finishes.
    """
    model = build.load(icons.HERE / "guns" / f"{name}.py")
    tw, th = model._pack()
    original = model._paint(tw, th).load()
    atlas = Image.new("RGBA", (tw * scale, th * scale))
    out = atlas.load()
    for bone in model.bones.values():
        for cube in bone.cubes:
            if cube.skin:
                continue
            for face, rect in cube.uv.items():
                u, v, w, h = cube.uv[face] = tuple(n * scale for n in rect)
                for j in range(h):
                    for i in range(w):
                        base = original[(u + i) // scale, (v + j) // scale][:3]
                        rgb = pixel(bone.name, cube, face, i, j, w, h, base)
                        out[u + i, v + j] = (*base, 255) if rgb is None else (*rgb, 255)
    return model, atlas


def export(name, skin, pixel, scale=1):
    """Write both ports' shared atlas and attachment-aware inventory geometry."""
    if name == "usp" and skin in ("the_traitor", "neo_noir", "pearl"):
        from usp_suppressors import coat
        body = pixel
        def pixel(bone, cube, face, i, j, w, h, base):
            if bone == "att_suppressor_9mm":
                return coat(skin, cube, face, i, j, w, h)
            return body(bone, cube, face, i, j, w, h, base)
    model, atlas = bake(name, pixel, scale)
    path = TEXTURES / skin / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(path)
    icons.export_geometry(name, model=model, directory=icons.GEOMETRY / "skins" / skin, texture=atlas)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    hidden = icons.hidden_bones(model, icons.default_attachments().get(name, {}))
    view = icons.VIEWS["gun"]
    faces = sprite.project(model, view, hidden=hidden, texture=atlas)
    icon = icons.OUT / "skins" / skin / f"{name}.png"
    icon.parent.mkdir(parents=True, exist_ok=True)
    sprite.rasterize(faces, icons.SIZE, 8, view.margin).save(icon)
    preview(model, atlas, hidden, PREVIEWS / f"{skin}-{name}.png")
    if name == "usp":
        fitted = icons.hidden_bones(model, {"MUZZLE": "suppressor_9mm"})
        preview(model, atlas, fitted, PREVIEWS / f"{skin}-{name}-suppressed.png", direction=(1., -.09, -.05))
    return path


def preview(model, atlas, hidden, path, direction=(-1.0, -0.30, 0.23), size=(1080, 560)):
    """Orthographic inspection of the painted faces. The icon renderer averages each face."""
    import numpy as np

    def unit(v):
        return v / np.linalg.norm(v)

    # Top left, top right and bottom left of the UV rectangle in world_faces order.
    uv_corners = {"east": (2, 1, 3), "west": (3, 2, 0), "north": (2, 1, 3),
                  "south": (3, 2, 0), "up": (0, 3, 1), "down": (3, 2, 0)}
    forward = unit(np.asarray(direction))
    right = unit(np.cross(forward, (0, 1, 0)))
    camera = np.array([right, np.cross(forward, right), forward]).T
    light = unit(np.array([0.45, 0.85, -0.27]))
    model.fix_coplanar_overlaps()
    faces = []
    for _, cube, face, pts in model.world_faces(hidden=hidden):
        if cube.skin:
            continue
        p = np.asarray(pts)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if n @ forward >= -1.e-9:
            continue
        faces.append((p @ camera, uv_corners[face], cube.uv[face], .83 + .26 * (unit(n) @ light)))

    projected = np.vstack([p[:, :2] for p, *_ in faces])
    center = (projected.min(0) + projected.max(0)) / 2
    scale = min((np.asarray(size) - 64) / np.ptp(projected, axis=0))
    depth = np.full(size[::-1], np.inf)
    canvas = np.empty((*size[::-1], 3), dtype=np.uint8)
    canvas[:] = (22, 26, 34)
    tex = np.asarray(atlas)[:, :, :3]
    for pts, corners, (u, v, w, h), brightness in faces:
        pts[:, :2] = (pts[:, :2] - center) * scale + np.asarray(size) / 2
        x0, y0 = np.floor(pts[:, :2].min(0)).astype(int)
        x1, y1 = np.ceil(pts[:, :2].max(0)).astype(int)
        top, side, bottom = pts[list(corners)]
        du, dv = side - top, bottom - top
        y, x = np.mgrid[y0:y1, x0:x1] + 0.5
        dx, dy = x - top[0], y - top[1]
        det = du[0] * dv[1] - du[1] * dv[0]
        a = (dv[1] * dx - dv[0] * dy) / det
        b = (du[0] * dy - du[1] * dx) / det
        z = top[2] + a * du[2] + b * dv[2]
        zbuf = depth[y0:y1, x0:x1]
        show = (a >= 0) & (a < 1) & (b >= 0) & (b < 1) & (z < zbuf)
        zbuf[show] = z[show]
        color = tex[v + (h * b[show]).astype(int), u + (w * a[show]).astype(int)]
        canvas[y0:y1, x0:x1][show] = np.minimum(255, color * brightness)
    Image.fromarray(canvas).save(path)
