package com.modernarmory.client;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import com.modernarmory.client.Casings.Casing;

/**
 * The cases lying still, and how the next one comes to rest among them. A case is a short round bar; its front and
 * back halves each rest on whatever is highest under them (the floor, or another case), which gives both its height and
 * its natural tilt, so cases heap up instead of sinking into each other. Kept in a grid of {@link #CELL} m columns, so a
 * case only ever looks at its neighbours. tools/texgen/casing_preview.py simulates the same: change both.
 */
final class CasingPile {
    /** Wider than any two cases reach across each other (two .50 BMG: 0.22 m), so 3 x 3 columns are enough. */
    private static final double CELL = 0.25;

    private final Map<Long, List<Casing>> cells = new HashMap<>();
    /** Results of the last {@link #seat}: height of the case's middle, and its tilt (radians, mouth up). */
    double y, pitch;

    private double distSqr, along;

    void clear() {
        cells.clear();
    }

    private static int cell(double v) {
        return (int) Math.floor(v / CELL);
    }

    private static long key(int cx, int cz) {
        return ((long) cx << 32) | (cz & 0xffffffffL);
    }

    void add(Casing c) {
        cells.computeIfAbsent(key(cell(c.x), cell(c.z)), k -> new ArrayList<>()).add(c);
    }

    void remove(Casing c) {
        long k = key(cell(c.x), cell(c.z));
        List<Casing> list = cells.get(k);
        if (list != null && list.remove(c) && list.isEmpty()) cells.remove(k);
    }

    /** Every resting case near enough to touch one at (x, z). */
    List<Casing> near(double x, double z) {
        List<Casing> out = new ArrayList<>();
        int cx = cell(x), cz = cell(z);
        for (int i = cx - 1; i <= cx + 1; i++)
            for (int k = cz - 1; k <= cz + 1; k++) {
                List<Casing> list = cells.get(key(i, k));
                if (list != null) out.addAll(list);
            }
        return out;
    }

    /**
     * Where {@code c} would lie at (x, z) on a floor at height {@code floor}: sets {@link #y} and {@link #pitch}.
     * Cases higher than {@code ceiling} or below the floor don't count.
     */
    double seat(Casing c, List<Casing> near, double x, double z, double floor, double ceiling) {
        double front = half(c, near, x, z, floor, ceiling, 0, c.half);
        double back = half(c, near, x, z, floor, ceiling, -c.half, 0);
        y = (front + back) / 2;
        pitch = Math.max(-1, Math.min(1, Math.atan2(front - back, c.half * 1.3)));
        return y;
    }

    /** Height the case's axis needs so that the part of it from {@code from} to {@code to} touches nothing. */
    private double half(Casing c, List<Casing> near, double x, double z, double floor, double ceiling, double from, double to) {
        double dx = Math.cos(c.yaw), dz = Math.sin(c.yaw), best = floor + c.radius;
        for (int i = 0; i < near.size(); i++) {
            Casing o = near.get(i);
            if (o == c || o.y > ceiling || o.y < floor) continue;
            double reach = c.radius + o.radius, far = c.half + o.half + reach;
            double ox = o.x - x, oz = o.z - z;
            if (ox * ox + oz * oz > far * far) continue;
            closest(x, z, dx, dz, from, to, o.x, o.z, Math.cos(o.yaw), Math.sin(o.yaw), o.half);
            if (distSqr < reach * reach)
                best = Math.max(best, o.y + along * Math.sin(o.pitch) + Math.sqrt(reach * reach - distSqr));
        }
        return best;
    }

    /** Closest approach, seen from above, of p + d s (s from a0 to a1) and q + e t (t from -h to h): {@link #distSqr}, {@link #along} = t. */
    private void closest(double px, double pz, double dx, double dz, double a0, double a1,
                         double qx, double qz, double ex, double ez, double h) {
        double b = dx * ex + dz * ez, rx = px - qx, rz = pz - qz;
        double c = dx * rx + dz * rz, f = ex * rx + ez * rz, den = 1 - b * b;
        double s = den > 1e-4 ? clamp((b * f - c) / den, a0, a1) : (a0 + a1) / 2;
        double t = clamp(b * s + f, -h, h);
        s = clamp(b * t - c, a0, a1);
        t = clamp(b * s + f, -h, h);
        double x = rx + dx * s - ex * t, z = rz + dz * s - ez * t;
        distSqr = x * x + z * z;
        along = t;
    }

    private static double clamp(double v, double lo, double hi) {
        return v < lo ? lo : Math.min(v, hi);
    }
}
