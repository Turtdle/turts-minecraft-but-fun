package com.modernarmory.client;

import com.modernarmory.gun.Feed;
import com.modernarmory.gun.GunCategory;
import com.modernarmory.gun.GunDefinition;
import com.modernarmory.item.GunItem;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.AnimationUtils;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.common.asm.enumextension.EnumProxy;
import net.neoforged.neoforge.client.IArmPoseTransformer;

/**
 * Two-handed reload, evaluated on the same normalized clock as the weapon parts.
 * The firing hand carries the whole gun. The other arm follows the magazine, goes
 * to the belt, seats the replacement and works the action before shouldering.
 */
public final class ReloadPose {
    public static final EnumProxy<HumanoidModel.ArmPose> ARM_POSE = new EnumProxy<>(HumanoidModel.ArmPose.class,
            true, true, (IArmPoseTransformer) ReloadPose::transform);

    static float progress(int id, ItemStack stack) {
        return ReloadView.progress(id, stack, Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false));
    }

    private static void transform(HumanoidModel<?> model, HumanoidRenderState state, HumanoidArm arm) {
        if (!(state instanceof AvatarRenderState avatar)) {
            AnimationUtils.animateCrossbowHold(model.rightArm, model.leftArm, model.head, state.mainArm == HumanoidArm.RIGHT);
            return;
        }
        int id = avatar.id;
        ItemStack stack = state.getMainHandItemStack();
        boolean right = state.mainArm == HumanoidArm.RIGHT;
        float t = progress(id, stack);
        if (t < 0 || !(stack.getItem() instanceof GunItem gun)) {
            AnimationUtils.animateCrossbowHold(model.rightArm, model.leftArm, model.head, right);
            return;
        }
        pose(model, right, gun.definition(), t, ReloadView.empty(id), ReloadView.first(id), ReloadView.last(id));
    }

    public static void pose(HumanoidModel<?> model, boolean rightHanded, GunDefinition gun, float progress, boolean empty) {
        pose(model, rightHanded, gun, progress, empty, true, true);
    }

    /** Tube feeds run once per shell. Stay at the loading port between inserts. */
    private static void pose(HumanoidModel<?> model, boolean rightHanded, GunDefinition gun, float t, boolean empty,
                             boolean first, boolean last) {
        AnimationUtils.animateCrossbowHold(model.rightArm, model.leftArm, model.head, rightHanded);
        var feed = gun.spec().feed();
        boolean tube = feed == Feed.TUBE, belt = feed == Feed.BELT, cylinder = feed == Feed.CYLINDER;
        boolean sidearm = gun.spec().category() == GunCategory.PISTOL;
        boolean bullpup = gun.modelId().equals("aug") || gun.modelId().equals("famas");
        float in = tube && !first ? 1 : ease(t, 0, tube ? .26f : .16f);
        float out = tube && !last ? 0 : ease(t, (empty || belt || cylinder) ? .86f : .79f, 1);
        float weight = in * (1 - out);
        if (weight <= 0) return;

        // All moments below are fractions of the corresponding reload[_empty] clip.
        // handDown reaches for ammo, high works the top of the receiver, push drives it home.
        float handDown, high, push, rack, tip = 0;
        if (tube) {
            float seat = empty ? .59f : .75f;
            handDown = span(t, .02f, .27f, .36f, seat);
            high = empty ? span(t, .38f, .54f, .62f, .74f) : 0;
            push = pulse(t, seat, .115f);
            rack = empty ? pulse(t, .81f, .105f) : 0;
        } else if (cylinder) {
            tip = span(t, .13f, .24f, .31f, .46f);
            handDown = span(t, .29f, .43f, .48f, .64f);
            high = span(t, .04f, .14f, .29f, .4f) + span(t, .46f, .62f, .8f, .88f);
            push = pulse(t, .65f, .08f);
            rack = pulse(t, .845f, .07f);
        } else if (belt) {
            float lid = empty ? t / .84f : t;
            high = span(lid, .01f, .13f, .18f, .27f) + span(lid, .58f, .69f, .8f, .86f);
            handDown = span(lid, .29f, .38f, .45f, .58f);
            push = pulse(lid, .58f, .065f) + pulse(lid, .85f, .06f);
            rack = empty ? pulse(t, .805f, .085f) : 0;
        } else if (gun.modelId().equals("m24")) {
            // Internal magazine. A short downward press for each visible round.
            push = empty ? pulse(t,.26f,.06f) + pulse(t,.39f,.06f) + pulse(t,.51f,.06f)
                            + pulse(t,.64f,.06f) + pulse(t,.77f,.06f)
                         : pulse(t,.35f,.08f) + pulse(t,.52f,.08f) + pulse(t,.69f,.08f);
            high = span(t, .08f, .22f, .78f, .9f);
            handDown = .32f * high * (1 - push);
            rack = pulse(t, .125f, .085f) + pulse(t, .86f, .07f);
        } else {
            Swap swap = Swap.forClip(gun.modelId(), empty);
            handDown = span(t, swap.pull, swap.out, swap.back, swap.seat);
            push = pulse(t, swap.seat, .075f);
            if (swap == Swap.MP5) {
                high = span(t, .01f, .13f, .22f, .31f) + span(t, .69f, .79f, .83f, .9f);
                rack = pulse(t, .18f, .075f) + pulse(t, .845f, .07f);
            } else {
                boolean charge = swap == Swap.CHARGE || swap == Swap.BOLT;
                high = charge ? span(t, swap.seat, .64f, .79f, .88f) : 0;
                rack = charge ? pulse(t, .735f, .12f) : empty ? pulse(t, .795f, .075f) : 0;
            }
        }

        ModelPart grip = rightHanded ? model.rightArm : model.leftArm;
        ModelPart free = rightHanded ? model.leftArm : model.rightArm;
        float sign = rightHanded ? 1 : -1;
        float look = model.head.xRot;
        // Turn the chest into the load. Both shoulders travel with its yaw.
        float twist = sign * weight * ((belt ? .21f : .13f) + handDown * .06f - rack * .09f);
        model.body.yRot = twist;
        model.rightArm.z = Mth.sin(twist) * 5;
        model.leftArm.z = -model.rightArm.z;
        model.rightArm.x = -Mth.cos(twist) * 5;
        model.leftArm.x = -model.rightArm.x;
        model.head.xRot = Mth.lerp(weight, look, .24f + .35f * look + .075f * handDown - .06f * rack);

        // The weapon stays in front of the torso even when the player looks straight up or down.
        float pitch = sidearm ? -1.31f : belt ? -1.08f : tube ? -1.22f : -1.18f;
        float roll = cylinder ? .46f : sidearm ? .34f : tube ? -.34f : belt ? -.12f : .29f;
        float inward = bullpup ? .70f : sidearm ? .42f : .54f;
        float lift = .09f * push + .22f * tip - .08f * handDown;
        grip.xRot = Mth.lerp(weight, grip.xRot, pitch + look * .19f - lift + .12f * rack);
        grip.yRot = Mth.lerp(weight, grip.yRot, sign * (-inward + .11f * rack - .04f * push));
        grip.zRot = sign * weight * (roll - .17f * high + .06f * handDown - .17f * rack);

        // A rigid Minecraft arm needs a shallower arc than the first-person rig.
        // Stay under the detached magazine even at its lowest point, then seat it.
        float reach = (bullpup ? .82f : sidearm ? .65f : .55f) + .15f * high;
        float port = pitch + look * .17f + (sidearm ? .20f : .13f) - .48f * high;
        float low = belt || tube || bullpup ? -.34f : cylinder ? -.46f : sidearm ? -.64f : -.50f;
        float inwardReach = sidearm ? .37f : belt || tube ? .12f : .24f;
        float sweep = handDown * (1 - handDown);
        free.xRot = Mth.lerp(weight, free.xRot, Mth.lerp(handDown, port, low) - .14f * push + .23f * rack);
        free.yRot = Mth.lerp(weight, free.yRot, sign * (Mth.lerp(handDown, reach, inwardReach) - .12f * rack));
        free.zRot = sign * weight * (.08f - (belt || tube ? .18f : .09f) * handDown - .12f * sweep + .12f * rack);
    }

    private static float ease(float t, float a, float b) {
        float x = Mth.clamp((t - a) / (b - a), 0, 1);
        return x * x * (3 - 2 * x);
    }

    private static float span(float t, float start, float peak, float release, float end) {
        return ease(t, start, peak) * (1 - ease(t, release, end));
    }

    private static float pulse(float t, float center, float radius) {
        return span(t, center - radius, center, center, center + radius);
    }

    private enum Swap {
        TACTICAL(.17f, .33f, .45f, .66f),
        RELEASE(.15f, .28f, .38f, .56f),
        CHARGE(.13f, .24f, .33f, .48f),
        BOLT(.14f, .25f, .36f, .52f),
        MP5(.32f, .43f, .53f, .68f);

        final float pull, out, back, seat;
        Swap(float pull, float out, float back, float seat) {
            this.pull = pull;
            this.out = out;
            this.back = back;
            this.seat = seat;
        }

        static Swap forClip(String model, boolean empty) {
            if (!empty) return TACTICAL;
            return switch (model) {
                case "mp5" -> MP5;
                case "m2010" -> BOLT;
                case "aa12", "ak47", "aug", "awm", "famas", "m107", "m14", "m26mass", "mk13", "mk21", "mk22",
                     "saiga12", "scorpion_evo3", "vector" -> CHARGE;
                default -> RELEASE;
            };
        }
    }

    private ReloadPose() {}
}
