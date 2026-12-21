package com.modernarmory.client;

import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import com.modernarmory.gun.GunCategory;
import com.modernarmory.gun.InspectClip;
import com.modernarmory.item.GunAnimations;
import com.modernarmory.item.GunItem;
import com.modernarmory.network.GunActionPayload;
import com.modernarmory.network.InspectStep;
import com.modernarmory.registry.ModPlayerData;
import com.modernarmory.server.GunHandler;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.AnimationUtils;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

import net.neoforged.fml.common.asm.enumextension.EnumProxy;
import net.neoforged.neoforge.client.IArmPoseTransformer;
import net.neoforged.neoforge.client.network.ClientPacketDistributor;

import com.geckolib.animatable.GeoItem;

/** Predict the local gesture immediately. Other players sample the server's transient step. */
public final class InspectPose {
    private static InspectStep local;

    static void tick(LocalPlayer player, int slot, boolean ready) {
        boolean pressed = false;
        while (KeyBindings.INSPECT.consumeClick()) pressed = true;
        if (local != null && (player != local.player() || !local.active())) local = null;
        ItemStack stack = player.getMainHandItem();
        if (!ready || !player.isAlive() || !(stack.getItem() instanceof GunItem gun)
                || !GunAnimations.hasId(stack) || FlashCover.progress(player.getId()) > 0
                || ReloadView.progress(player.getId(), stack, 0) >= 0) {
            cancel();
            return;
        }
        long instance = GeoItem.getId(stack);
        if (local != null && (slot != local.slot() || instance != local.instanceId())) cancel();
        if (!pressed || local != null) return;
        local = new InspectStep(player, instance, slot, player.tickCount, InspectClip.of(gun.spec()).ticks());
        ClientPacketDistributor.sendToServer(new GunActionPayload(GunHandler.ACTION_INSPECT));
    }

    static void cancel() {
        if (local == null) return;
        local = null;
        ClientPacketDistributor.sendToServer(new GunActionPayload(GunHandler.ACTION_STOP_INSPECT));
    }

    static boolean localActive() { return local != null; }

    static float progress(int id, ItemStack stack, float partial) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || !(mc.level.getEntity(id) instanceof Player player)) return -1;
        var step = player == mc.player ? local : player.getExistingDataOrNull(ModPlayerData.INSPECT);
        if (step == null || step.player() != player || !step.active() || !GunAnimations.hasId(stack)
                || GeoItem.getId(stack) != step.instanceId()) return -1;
        var held = player.getMainHandItem();
        if (held != stack && (held.getItem() != stack.getItem() || !GunAnimations.hasId(held)
                || GeoItem.getId(held) != step.instanceId())) return -1;
        return Math.clamp((player.tickCount - step.startTick() + partial) / step.ticks(), 0f, 1f);
    }

    // Cubic Hermite interpolation with flat tangents at each local extremum.
    // This keeps the wrist moving through intermediate keys without overshooting a hold.
    private static float tangent(float a, float b) {
        return a * b <= 0 ? 0 : 2 * a * b / (a + b);
    }

    private static float channel(float[][] keys, int i, int axis, float t) {
        float[] a = keys[i], b = keys[i + 1];
        float span = b[0] - a[0], u = (t - a[0]) / span;
        float d = (b[axis] - a[axis]) / span;
        float m = i == 0 ? 0 : tangent((a[axis] - keys[i-1][axis]) / (a[0] - keys[i-1][0]), d);
        float n = i+2 == keys.length ? 0 : tangent(d, (keys[i+2][axis] - b[axis]) / (keys[i+2][0] - b[0]));
        return Mth.lerp(u*u*(3-2*u), a[axis], b[axis]) + span*u*(1-u)*((1-u)*m-u*n);
    }

    private record Pose(float x, float y, float z, float yaw, float pitch, float roll, float release, float weight) {}

    private static Pose sample(InspectClip clip, float t) {
        float[][] keys = clip.keys();
        int last = keys.length - 1;
        float w = Math.min(1, Math.min(t / keys[0][0], (1-t) / (1-keys[last][0])));
        t = Mth.clamp(t, keys[0][0], keys[last][0]);
        int i = 0;
        while (i < last-1 && keys[i+1][0] < t) i++;
        return new Pose(channel(keys,i,1,t), channel(keys,i,2,t), channel(keys,i,3,t),
                channel(keys,i,4,t), channel(keys,i,5,t), channel(keys,i,6,t), channel(keys,i,7,t), w*w*(3-2*w));
    }

    public static Frame frame(GunItem gun, ItemStack stack, float partial, Player owner, boolean first) {
        if (owner == null || (first && local == null)) return null;
        var clip = InspectClip.of(gun.spec());
        if (!first && clip.rollDegrees().isEmpty()) return null;
        float t = progress(owner.getId(), stack, partial);
        if (t < 0) return null;
        if (!first) return new Frame(clip, t, null, null, null, null);
        var f = gun.spec().viewClass().framing();
        var p = sample(clip, t);
        float unit = f.fpScale() / 16;
        float hip = (float)Math.toRadians(f.hipYawDeg());
        float handed = owner.getMainArm() == HumanoidArm.LEFT ? -1 : 1;
        // Undo the ordinary hip cant, then rotate about the receiver instead of the model origin.
        var target = new Vector3f(handed * (p.x - f.originX()/unit), p.y - f.originY()/unit,
                p.z - f.originZ()/unit).rotateY(-hip);
        var q = new Quaternionf().rotationYXZ(((float)Math.toRadians(p.yaw)*handed - hip) * p.weight,
                (float)Math.toRadians(p.pitch)*p.weight, (float)Math.toRadians(p.roll)*handed*p.weight);
        var focus = new Vector3f(0, clip.focus()[0], clip.focus()[1]);
        var shift = new Vector3f(focus).lerp(target, p.weight).sub(focus.rotate(q));
        // Counter-rotate at each wrist. Release the fore-end before crossing the body.
        var inverse = new Quaternionf(q).conjugate();
        var release = new Vector3f(-4*handed, -14, 1).mul(p.weight*p.release).rotate(inverse);
        return new Frame(clip, t, q, shift, inverse, release);
    }

    /** Third person only needs the moving parts. The avatar's arms carry the rest of the model. */
    public record Frame(InspectClip clip, float t, Quaternionf turn, Vector3f shift, Quaternionf inverse, Vector3f release) {
        public boolean affects(String name) {
            return clip.rollDegrees().containsKey(name)
                    || (turn != null && (name.equals("root") || name.equals("right_arm") || name.equals("left_arm")));
        }

        public Vector3f offset(String name) {
            return name.equals("root") ? shift : name.equals("left_arm") ? release : new Vector3f();
        }

        public Vector3f rotation(String name, float rx, float ry, float rz) {
            var roll = clip.rollDegrees().get(name);
            if (roll != null) {
                int i = 0;
                while (i < roll.length-2 && roll[i+1][0] < t) i++;
                return new Vector3f(rx, ry, rz + (float)Math.toRadians(channel(roll, i, 1, t)));
            }
            var q = name.equals("root") ? turn : new Quaternionf(inverse).rotateZYX(rz, ry, rx);
            // JOML 1.10.5's getEulerAnglesZYX has the wrong sign on one axis.
            var m = new Matrix3f().set(q);
            return new Vector3f((float)Math.atan2(m.m12(), m.m22()),
                    (float)Math.asin(Math.clamp(-m.m02(), -1f, 1f)), (float)Math.atan2(m.m01(), m.m00()));
        }
    }

    public static final EnumProxy<HumanoidModel.ArmPose> ARM_POSE = new EnumProxy<>(HumanoidModel.ArmPose.class,
            true, true, (IArmPoseTransformer) InspectPose::transform);

    private static void transform(HumanoidModel<?> model, HumanoidRenderState state, HumanoidArm arm) {
        if (!(state instanceof AvatarRenderState avatar)) {
            AnimationUtils.animateCrossbowHold(model.rightArm, model.leftArm, model.head, state.mainArm == HumanoidArm.RIGHT);
            return;
        }
        int id = avatar.id;
        ItemStack stack = state.getMainHandItemStack();
        boolean right = state.mainArm == HumanoidArm.RIGHT;
        AnimationUtils.animateCrossbowHold(model.rightArm, model.leftArm, model.head, right);
        float t = progress(id, stack, Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false));
        if (t < 0 || !(stack.getItem() instanceof GunItem gun)) return;
        var p = sample(InspectClip.of(gun.spec()), t);
        boolean pistol = gun.spec().category() == GunCategory.PISTOL;
        ModelPart grip = right ? model.rightArm : model.leftArm;
        ModelPart free = right ? model.leftArm : model.rightArm;
        float sign = right ? 1 : -1;
        float w = p.weight, sweep = p.yaw / 75f, cant = p.roll / 55f;
        float twist = sign*w*(.14f*sweep - .07f*cant);
        model.body.yRot = twist;
        model.rightArm.z = Mth.sin(twist) * 5;
        model.leftArm.z = -model.rightArm.z;
        model.rightArm.x = -Mth.cos(twist) * 5;
        model.leftArm.x = -model.rightArm.x;
        float lift = p.pitch * .009f + (p.y+2) * .04f;
        float look = model.head.xRot;
        model.head.xRot = Mth.lerp(w, look, .25f + .24f*look - .45f*lift);
        model.head.yRot = Mth.lerp(w, model.head.yRot, -sign*.18f*sweep);
        // The avatar's hand carries the item. Use a smaller arc to keep the stock clear of the face.
        float pitch = (pistol ? -1.31f : -1.1f) - lift + .16f*look;
        grip.xRot = Mth.lerp(w, grip.xRot, pitch);
        grip.yRot = Mth.lerp(w, grip.yRot, sign*(-.43f - .34f*sweep));
        grip.zRot = sign*w*(.54f*cant + .35f*sweep);
        free.xRot = Mth.lerp(w, free.xRot, Mth.lerp(p.release, pitch+.08f, -.45f));
        free.yRot = Mth.lerp(w, free.yRot, sign*Mth.lerp(p.release, .78f-.34f*sweep, .15f));
        free.zRot = sign*w*(.13f*cant-.12f*p.release);
    }

    private InspectPose() {}
}
