package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.*;

import com.modernarmory.ModernArmory;
import com.modernarmory.gun.Guns;
import com.modernarmory.gun.InspectClip;
import com.modernarmory.network.InspectStep;
import com.modernarmory.registry.ModItems;
import com.modernarmory.registry.ModPlayerData;
import com.mojang.authlib.GameProfile;
import io.netty.buffer.Unpooled;
import java.util.List;
import java.util.UUID;
import net.minecraft.client.CameraType;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;

/** -Pscenario=inspect. A short -Pguns list captures the entire first-person motion at 20 Hz. */
final class AutoTestInspect {
    private static int checks, failures;

    static void script(List<String> ids) {
        at(20, () -> {
            cmd("gamemode creative");
            cmd("gamerule minecraft:send_command_feedback false");
            cmd("clear @s");
            cmd("time set noon");
            cmd("weather clear");
            cmd("tp @s 0.5 -60 0.5 180 0");
            cmd("summon minecraft:armor_stand -3.5 -58.8 -1.5 {Rotation:[-69f,0f],Invisible:1b,NoGravity:1b,Marker:1b}");
        });
        at(35, () -> {
            client().options.setCameraType(CameraType.FIRST_PERSON);
            client().options.fov().set(70);
            look(180, 0);
        });
        int next = 40;
        for (String id : ids) {
            var gun = Guns.byId(id);
            int duration = InspectClip.of(gun.spec()).ticks();
            int start = next + Math.max(12, gun.spec().drawTicks()+7);
            at(next, () -> equip(id));
            if (gun.spec().drawTicks() > 0) {
                at(next+5, AutoTestInspect::press);
                at(next+7, () -> check(id+" draw has priority", !InspectPose.localActive()));
            }
            at(start, AutoTestInspect::press);
            at(start+6, () -> {
                check(id+" interpolates", progress(.1f) >= 0 && progress(.9f) > progress(.1f));
                check(id+" synced", synced());
                if (id.equals(ids.getFirst())) checkObserver();
            });
            at(start+9, AutoTestInspect::press);
            at(start+12, () -> check(id+" repeat does not restart", progress(0)*duration >= 10));
            if (ids.size() <= 8 || List.of("ak47", "anaconda", "deagle", "awm", "m590", "m249", "mp5", "m110").contains(id)) {
                for (int i=0; i<=duration+2; i++) {
                    String frame = "inspect_"+id+"_"+String.format(java.util.Locale.ROOT,"%03d",i);
                    at(start+i, () -> shot(frame));
                }
            } else {
                at(start+duration/3, () -> shot("inspect_a_"+id));
                at(start+duration*3/4, () -> shot("inspect_b_"+id));
            }
            at(start+duration+5, () -> {
                var stack = client().player.getMainHandItem();
                check(id+" settled with original ammo", !InspectPose.localActive() && !synced()
                        && stack.is(ModItems.gun(gun)) && ModItems.gun(gun).ammo(stack) == 3);
            });
            next = start+duration+7;
        }
        at(next, () -> {
            client().options.mainHand().set(net.minecraft.world.entity.HumanoidArm.LEFT);
            client().options.broadcastOptions();
            equip("m4");
        });
        at(next+32, AutoTestInspect::press);
        at(next+54, () -> {
            check("left handed", InspectPose.localActive() && synced()
                    && client().player.getMainArm() == net.minecraft.world.entity.HumanoidArm.LEFT);
            shot("inspect_left");
        });
        at(next+58, () -> {
            client().options.mainHand().set(net.minecraft.world.entity.HumanoidArm.RIGHT);
            client().options.broadcastOptions();
            client().player.getInventory().setSelectedSlot(1);
        });
        at(next+63, () -> {
            check("slot switch cancels", !InspectPose.localActive() && !synced());
            client().player.getInventory().setSelectedSlot(0);
        });
        next += 69;
        at(next, () -> {
            equip("anaconda");
            cameraFromStand(e -> true);
            client().options.fov().set(32);
            setHudHidden(true);
        });
        at(next+12, AutoTestInspect::press);
        at(next+34, () -> {
            check("third-person cylinder check", InspectPose.localActive() && synced());
            shot("inspect_cylinder");
        });
        at(next+81, () -> equip("ak47"));
        int start = next+115;
        at(start, AutoTestInspect::press);
        for (int i=0; i<72; i++) {
            String frame = "inspect_side_"+String.format(java.util.Locale.ROOT,"%03d",i);
            at(start+i, () -> shot(frame));
        }
        at(start+74, () -> {
            client().setCameraEntity(client().player);
            client().options.fov().set(70);
            setHudHidden(false);
        });
        at(start+78, AutoTestInspect::press);
        at(start+86, () -> {
            check("ready to aim", InspectPose.localActive() && synced());
            client().options.keyUse.setDown(true);
        });
        at(start+90, () -> {
            check("aim cancelled", !InspectPose.localActive() && !synced() && ClientState.isAiming());
            client().options.keyUse.setDown(false);
        });
        at(start+104, AutoTestInspect::press);
        at(start+113, () -> {
            check("ready to fire", InspectPose.localActive() && synced());
            client().options.keyAttack.setDown(true);
        });
        at(start+114, () -> client().options.keyAttack.setDown(false));
        at(start+119, () -> check("fire cancelled", !InspectPose.localActive() && !synced()
                && ClientState.secondsSinceShot() < 1));
        at(start+130, AutoTestInspect::press);
        at(start+139, () -> {
            check("ready to reload", InspectPose.localActive() && synced());
            KeyMapping.click(KeyBindings.RELOAD.getKey());
        });
        at(start+144, AutoTestInspect::press);
        at(start+147, () -> {
            check("reload takes priority", !InspectPose.localActive() && !synced()
                    && ReloadView.progress(client().player.getId(), client().player.getMainHandItem(), .5f) >= 0);
            ModernArmory.LOGGER.info("[inspect] {} / {} checks passed", checks-failures, checks);
            finish();
        });
    }

    private static void equip(String id) {
        String skin = switch (id) {
            case "ak47" -> ",turtsarmory:gun_skin=\"wild_lotus\",turtsarmory:attachments={OPTIC:\"red_dot\"}";
            case "anaconda" -> ",turtsarmory:gun_skin=\"fade\"";
            case "deagle" -> ",turtsarmory:gun_skin=\"pearl\"";
            case "awm" -> ",turtsarmory:gun_skin=\"sun_dragon\"";
            default -> "";
        };
        cmd("item replace entity @s weapon.mainhand with turtsarmory:"+id+"[turtsarmory:ammo=3"+skin+"]");
    }

    private static void press() { KeyMapping.click(KeyBindings.INSPECT.getKey()); }

    private static boolean synced() { return client().player.hasData(ModPlayerData.INSPECT); }

    private static float progress(float partial) {
        var p = client().player;
        return InspectPose.progress(p.getId(), p.getMainHandItem(), partial);
    }

    private static Minecraft client() { return Minecraft.getInstance(); }

    private static void checkObserver() {
        var level = client().level;
        var local = client().player;
        var step = local.getExistingDataOrNull(ModPlayerData.INSPECT);
        if (step == null) return; // already failed the setup check
        var remote = new RemotePlayer(level, new GameProfile(UUID.randomUUID(), "InspectTest"));
        remote.setId(1_000_001); // 26.3 normally assigns this from the spawn packet.
        remote.setPos(local.getX(), local.getY(), local.getZ());
        remote.tickCount = 4;
        remote.setItemInHand(InteractionHand.MAIN_HAND, local.getMainHandItem().copy());
        var buf = new RegistryFriendlyByteBuf(Unpooled.buffer(), level.registryAccess());
        level.addEntity(remote);
        try {
            InspectStep.SYNC.write(buf, step, true);
            remote.setData(ModPlayerData.INSPECT, InspectStep.SYNC.read(remote, buf, null));
            int id = remote.getId();
            var stack = remote.getMainHandItem();
            float t = InspectPose.progress(id, stack, .5f);
            check("late observer sees same phase", t >= 0 && Math.abs(t-progress(.5f)) < .1f);
            remote.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(stack.getItem()));
            check("different copy cancels", InspectPose.progress(id, remote.getMainHandItem(), .5f) < 0
                    && InspectPose.progress(id, stack, .5f) < 0);
        } finally {
            buf.release();
            level.removeEntity(remote.getId(), Entity.RemovalReason.DISCARDED);
        }
    }

    private static void check(String label, boolean ok) {
        checks++;
        if (!ok) failures++;
        ModernArmory.LOGGER.info("[inspect] {} {}", label, ok ? "PASS" : "FAIL");
    }

    private AutoTestInspect() {}
}
