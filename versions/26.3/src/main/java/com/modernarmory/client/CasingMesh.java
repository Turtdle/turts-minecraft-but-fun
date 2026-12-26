package com.modernarmory.client;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The model of one cartridge case, built once per kind from its real proportions (casings.json) at three levels of
 * detail: {@link #NEAR} (rim, shoulder, neck, both ends; up to 136 vertices), {@link #MID} (four-sided; 24-40) and
 * {@link #FAR} (a four-sided stick; 16). tools/texgen/casing_preview.py builds the same mesh: change both.
 *
 * <p>Axes: x along the case from its middle (base -, mouth +), then "up" and "side" across it. Eight floats a vertex: position,
 * texture u and v, normal. Four vertices a quad, anticlockwise seen from outside.
 */
final class CasingMesh {
    static final int NEAR = 0, MID = 1, FAR = 2;
    static final int STRIDE = 8;
    private static final double ATLAS_W = 64, ATLAS_H = 256, ROW = 16;
    private static final Map<String, float[][]> BUILT = new ConcurrentHashMap<>();

    /** The three meshes of a kind, indexed by level of detail. */
    static float[][] of(CasingData.Kind kind) {
        return BUILT.computeIfAbsent(kind.id(), id -> new float[][] {build(kind, NEAR), build(kind, MID), build(kind, FAR)});
    }

    /** {distance from the base, radius} from base to mouth, mm. */
    private static List<double[]> rings(CasingData.Kind c, int lod) {
        List<double[]> out = new ArrayList<>();
        double base = c.base() / 2, neck = c.neck() / 2, len = c.length();
        boolean bottle = c.shoulderAt() > 0;
        if (lod == FAR) {
            out.add(new double[] {0, base});
            out.add(new double[] {len, bottle ? (base + neck) / 2 : base});
            return out;
        }
        if (lod == NEAR && c.rim() > c.base() * 1.03) {
            out.add(new double[] {0, c.rim() / 2});
            out.add(new double[] {len * 0.03, c.rim() / 2});
            out.add(new double[] {len * 0.04, base});
        } else {
            out.add(new double[] {0, base});
        }
        if (bottle) {
            out.add(new double[] {c.shoulderAt(), c.shoulder() / 2});
            if (lod == NEAR) out.add(new double[] {c.neckAt(), neck});
        }
        out.add(new double[] {len, neck});
        return out;
    }

    private static float[] build(CasingData.Kind c, int lod) {
        int sides = lod == NEAR ? c.sides() : 4;
        double len = c.length(), top = c.row() * ROW;
        List<double[]> rings = rings(c, lod);
        List<double[]> out = new ArrayList<>();
        for (int s = 0; s + 1 < rings.size(); s++) {
            double[] p = rings.get(s), q = rings.get(s + 1);
            double dx = q[0] - p[0], dr = q[1] - p[1], slant = Math.hypot(dx, dr);
            double na = -dr / slant, nr = dx / slant;
            for (int i = 0; i < sides; i++) {
                side(out, p, i, sides, len, top, na, nr);
                side(out, p, i + 1, sides, len, top, na, nr);
                side(out, q, i + 1, sides, len, top, na, nr);
                side(out, q, i, sides, len, top, na, nr);
            }
        }
        if (lod != FAR) {
            for (int j = 1; j < sides - 1; j += 2) { // a fan of quads over each end
                for (int k : new int[] {0, j + 2, j + 1, j}) cap(out, rings.get(0), k, sides, len, top, 40, -1);
                for (int k : new int[] {0, j, j + 1, j + 2}) cap(out, rings.get(rings.size() - 1), k, sides, len, top, 56, 1);
            }
        }
        float[] v = new float[out.size() * STRIDE];
        for (int i = 0; i < out.size(); i++)
            for (int k = 0; k < STRIDE; k++) v[i * STRIDE + k] = (float) out.get(i)[k];
        return v;
    }

    private static void side(List<double[]> out, double[] ring, int k, int sides, double len, double top, double na, double nr) {
        double a = 2 * Math.PI * k / sides, cos = Math.cos(a), sin = Math.sin(a), mm = CasingData.MM;
        out.add(new double[] {(ring[0] - len / 2) * mm, ring[1] * cos * mm, ring[1] * sin * mm,
                (0.02 + 31.96 * ring[0] / len) / ATLAS_W, (top + 0.02 + 15.96 * k / sides) / ATLAS_H, na, nr * cos, nr * sin});
    }

    private static void cap(List<double[]> out, double[] ring, int k, int sides, double len, double top, double uMid, double na) {
        double a = 2 * Math.PI * k / sides, cos = Math.cos(a), sin = Math.sin(a), mm = CasingData.MM;
        out.add(new double[] {(ring[0] - len / 2) * mm, ring[1] * cos * mm, ring[1] * sin * mm,
                (uMid + 7.9 * sin) / ATLAS_W, (top + 8 - 7.9 * cos) / ATLAS_H, na, 0, 0});
    }

    private CasingMesh() {}
}
