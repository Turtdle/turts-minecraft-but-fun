package com.modernarmory.client;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.joml.Matrix4f;
import org.joml.Vector3f;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.modernarmory.ModernArmory;
import com.modernarmory.gun.GunView;
import com.modernarmory.gun.ViewClass;
import com.modernarmory.item.GunItem;

import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ViewportEvent;

/**
 * Where a held gun's ejection port is in the world, and which way the gun's right, top and back point. The port is
 * the {@code shell_eject} locator of the gun's model (guns without one: {@code ports} in casings.json).
 *
 * <p>First person repeats the hand transforms of ClientState.onRenderHand (hip, aimed, or on the way), then moves the point
 * so that it sits behind the port ON SCREEN: hands are drawn with their own field of view. Third person
 * repeats the player model's two-handed hold (model.AnimationUtils.animateCrossbowHold, ItemInHandLayer).
 */
final class CasingPort {
    private static final String GEO = "/assets/" + ModernArmory.MODID + "/geo/item/%s.geo.json";
    /** Vanilla draws the first-person hand at this field of view, whatever the world's. */
    private static final double HAND_FOV = 70;
    private static final Map<String, float[]> PORTS = new ConcurrentHashMap<>();
    private static double worldFov = HAND_FOV;

    /** The port's place, and the gun's axes as unit vectors. */
    record Port(Vec3 at, Vec3 right, Vec3 up, Vec3 back) {}

    /** Remembers the world's field of view (GameRenderer.getFov is private); last, after everyone has changed it. */
    static void onComputeFov(ViewportEvent.ComputeFov event) {
        if (event.usedConfiguredFov()) worldFov = event.getFOV();
    }

    private static double worldFov() {
        return worldFov;
    }

    /** @param partial the moment within the shooter's current movement step (0 its start, 1 its end) */
    static Port of(LivingEntity shooter, GunItem gun, ItemStack stack, float partial) {
        Minecraft mc = Minecraft.getInstance();
        float[] m = PORTS.computeIfAbsent(gun.modelId(), CasingPort::read);
        boolean first = shooter == mc.player && mc.getCameraEntity() == shooter && mc.options.getCameraType().isFirstPerson();
        return first ? firstPerson(shooter, gun, stack, m, partial) : thirdPerson(shooter, gun, m, partial);
    }

    private static Port firstPerson(LivingEntity s, GunItem gun, ItemStack stack, float[] m, float partial) {
        ViewClass.Framing f = gun.spec().viewClass().framing();
        GunView v = GunViews.resolve(gun, stack);
        float p = ClientState.aimProgress(partial);
        p = p * p * (3 - 2 * p); // as onRenderHand
        double hip = Math.toRadians(f.hipYawDeg() * (1 - p)), cos = Math.cos(hip), sin = Math.sin(hip);
        double unit = f.fpScale() / 16;
        // the gun's origin sits at originX, mirrored in the left hand; the hip cant always turns about the right-hand origin
        double ox = s.getMainArm() == HumanoidArm.LEFT ? -2 * f.originX() : 0;
        double gx = ox + m[0] * unit, gy = m[1] * unit + 0.01, gz = m[2] * unit;
        double x = f.originX() + gx * cos + gz * sin + ClientState.adsX(f, v) * p;
        double y = f.originY() + gy + ClientState.adsY(f, v) * p;
        double z = f.originZ() - gx * sin + gz * cos + ClientState.adsZ(f, v) * p;
        if (!ClientState.scopedIn()) { // same spot on screen, seen through the world's field of view
            double k = Math.tan(Math.toRadians(worldFov() / 2)) / Math.tan(Math.toRadians(HAND_FOV / 2));
            x *= k;
            y *= k;
        }
        Vec3 fwd = Vec3.directionFromRotation(s.getXRot(), s.getYRot());
        double yaw = Math.toRadians(s.getYRot());
        Vec3 right = new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw));
        Vec3 up = right.cross(fwd);
        Vec3 back = fwd.scale(-1);
        Vec3 at = s.getEyePosition(partial).add(right.scale(x)).add(up.scale(y)).add(back.scale(z));
        return new Port(at, right.scale(cos).add(back.scale(-sin)), up, right.scale(sin).add(back.scale(cos)));
    }

    private static Port thirdPerson(LivingEntity s, GunItem gun, float[] m, float partial) {
        ViewClass.Transform t = gun.spec().viewClass().framing().thirdPerson();
        int hand = s.getMainArm() == HumanoidArm.LEFT ? -1 : 1;
        boolean crouch = s.isCrouching();
        float half = (float) Math.PI / 2, rad = (float) Math.PI / 180;
        float yaw = Mth.rotLerp(partial, s.yHeadRotO, s.yHeadRot); // with a gun up, the body faces where the head does
        float pitch = Mth.lerp(partial, s.xRotO, s.getXRot()) * rad;
        float size = s instanceof Player ? 0.9375f : 1f;
        Matrix4f pose = new Matrix4f()
                .rotateY((180 - yaw) * rad)
                .scale(s.getScale())
                .translate(0, crouch ? -0.125f : 0, 0)
                .scale(-size, -size, size)
                .translate(0, -1.501f, 0)
                // the arm, raised to the look
                .translate(-5 * hand / 16f, (crouch ? 5.2f : 2f) / 16f, 0)
                .rotateY(-0.3f * hand)
                .rotateX(-half + pitch + 0.1f + (crouch ? 0.4f : 0))
                // the item in its fist
                .rotateX(-half)
                .rotateY((float) Math.PI)
                .translate(hand / 16f, 0.125f, -0.625f)
                .translate(hand * t.translation()[0] / 16f, t.translation()[1] / 16f, t.translation()[2] / 16f)
                .rotateXYZ(t.rotation()[0] * rad, t.rotation()[1] * rad, t.rotation()[2] * rad)
                .scale(t.scale()[0], t.scale()[1], t.scale()[2])
                .translate(0, 0.01f, 0);
        Vector3f at = pose.transformPosition(new Vector3f(m[0] / 16, m[1] / 16, m[2] / 16));
        return new Port(s.getPosition(partial).add(at.x, at.y, at.z), axis(pose, 1, 0, 0), axis(pose, 0, 1, 0), axis(pose, 0, 0, 1));
    }

    private static Vec3 axis(Matrix4f pose, float x, float y, float z) {
        Vector3f v = pose.transformDirection(new Vector3f(x, y, z));
        return new Vec3(v.x, v.y, v.z).normalize();
    }

    /** shell_eject in model units: x right, y up, z back (Bedrock geometry files have x the other way round). */
    private static float[] read(String modelId) {
        float[] own = CasingData.port(modelId);
        if (own != null) return own;
        String path = String.format(GEO, modelId);
        try (InputStream in = CasingPort.class.getResourceAsStream(path)) {
            if (in == null) throw new java.io.FileNotFoundException(path);
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (JsonElement geo : root.getAsJsonArray("minecraft:geometry"))
                for (JsonElement b : geo.getAsJsonObject().getAsJsonArray("bones")) {
                    JsonObject bone = b.getAsJsonObject();
                    if (!bone.get("name").getAsString().equals("shell_eject")) continue;
                    JsonArray at = bone.getAsJsonArray("pivot");
                    return new float[] {-at.get(0).getAsFloat(), at.get(1).getAsFloat(), at.get(2).getAsFloat()};
                }
            ModernArmory.LOGGER.warn("gun model {} has no shell_eject locator: its cases leave from the middle", path);
        } catch (Exception e) {
            ModernArmory.LOGGER.warn("cannot read gun model {}: {}", path, e.toString());
        }
        return new float[] {0.8f, 5, 0};
    }

    private CasingPort() {}
}
