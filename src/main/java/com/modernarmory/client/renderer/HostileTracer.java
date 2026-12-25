package com.modernarmory.client.renderer;

import com.modernarmory.client.TracerOrigin;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/**
 * NPC gunfire, drawn so you can tell where it comes from: the whole line back to the gun, held for a moment after
 * the bullet lands (BulletEntity.LINGER) while it fades. Plain translucent colour, so it also reads against a bright sky.
 */
final class HostileTracer {
    private static final double LENGTH = 128, GLOW = 0.075, CORE = 0.026, GLOW_ANGLE = 0.0042, CORE_ANGLE = 0.0016;
    /** The line stops this far in front of your eyes instead of filling the screen when it passes your head. */
    private static final double CLEAR = 3, NEAR = 1.5;
    static final int RGB = 0xFF5522;

    /**
     * Around the bullet's own position. {@code leg}: metres flown since the gun or the last bounce. {@code camera}: from
     * the bullet to the eye. {@code share}: 1 in flight, fading to 0.
     */
    static void draw(VertexConsumer vc, PoseStack.Pose pose, Vec3 dir, double flown, double leg, Vec3 offset, Vec3 camera,
                     float share, int rgb) {
        double length = Math.min(leg - 0.8, LENGTH);
        if (length <= 0.01 || share <= 0) return;
        Vec3 head = offset.scale(TracerOrigin.fade(flown));
        Vec3 tail = dir.scale(-length).add(offset.scale(TracerOrigin.fade(Math.max(0, flown - length))));
        Vec3 along = head.subtract(tail).normalize();
        length = head.distanceTo(tail);
        double at = Mth.clamp(camera.subtract(tail).dot(along), 0, length);
        if (camera.distanceTo(tail.add(along.scale(at))) < NEAR) {
            length = at - CLEAR;
            if (length <= 0.5) return;
            head = tail.add(along.scale(length));
        }
        Vec3 side = along.cross(camera.subtract(head));
        if (side.lengthSqr() < 1e-8) return;
        side = side.normalize();
        double near = camera.distanceTo(head), far = camera.distanceTo(tail);
        line(vc, pose, head, tail, side.scale(Math.max(GLOW, near * GLOW_ANGLE)), side.scale(Math.max(GLOW, far * GLOW_ANGLE)),
                rgb >> 16 & 255, rgb >> 8 & 255, rgb & 255, (int) (165 * share), (int) (95 * share));
        // A little nearer the eye, along the line of sight: the same place on screen, but never lost behind the glow.
        line(vc, pose, head.lerp(camera, 0.01), tail.lerp(camera, 0.01), side.scale(Math.max(CORE, near * CORE_ANGLE)), side.scale(Math.max(CORE, far * CORE_ANGLE)),
                255, 232, 150, (int) (245 * share), (int) (150 * share));
    }

    private static void line(VertexConsumer vc, PoseStack.Pose pose, Vec3 head, Vec3 tail, Vec3 hs, Vec3 ts, int r, int g, int b, int ha, int ta) {
        vertex(vc, pose, head.add(hs), r, g, b, ha);
        vertex(vc, pose, head.subtract(hs), r, g, b, ha);
        vertex(vc, pose, tail.subtract(ts), r, g, b, ta);
        vertex(vc, pose, tail.add(ts), r, g, b, ta);
    }

    private static void vertex(VertexConsumer vc, PoseStack.Pose pose, Vec3 v, int r, int g, int b, int a) {
        vc.addVertex(pose, (float) v.x, (float) v.y, (float) v.z).setColor(r, g, b, a);
    }

    private HostileTracer() {}
}
