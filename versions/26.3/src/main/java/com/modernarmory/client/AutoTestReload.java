package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.*;

import com.modernarmory.ModernArmory;
import com.modernarmory.attachment.GunStats;
import com.modernarmory.attachment.GunAttachments;
import com.modernarmory.gun.Feed;
import com.modernarmory.gun.GunDefinition;
import com.modernarmory.gun.Guns;
import com.modernarmory.network.ReloadStep;
import com.modernarmory.registry.ModItems;
import com.modernarmory.registry.ModPlayerData;
import com.modernarmory.server.GunHandler;
import com.mojang.authlib.GameProfile;
import io.netty.buffer.Unpooled;
import java.util.List;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;

/** -Pscenario=reload_pose tests every gun. A short -Pguns list also captures a frame per tick. */
final class AutoTestReload {
    private static int checks, failures;

    static void script(List<String> ids) {
        at(20, () -> {
            cmd("gamemode creative");
            cmd("clear @s");
            cmd("time set noon");
            cmd("tp @s 0.5 -60 0.5 180 0");
            cmd("summon minecraft:armor_stand -3.5 -58.8 -1.5 {Rotation:[-69f,0f],Invisible:1b,NoGravity:1b,Marker:1b}");
        });
        at(45, () -> {
            look(180, 0);
            cameraFromStand(e -> true);
            hud(true);
            client().options.fov().set(32);
        });
        int t = 55;
        boolean film = ids.size() <= 6;
        for (String id : ids) {
            GunDefinition gun = Guns.byId(id);
            if (gun == null) throw new IllegalArgumentException("Unknown gun " + id);
            t = run(gun, t, film || List.of("glock17", "m4", "mp5", "m590", "anaconda", "m249").contains(id), false);
        }
        at(t, () -> {
            client().options.mainHand().set(net.minecraft.world.entity.HumanoidArm.LEFT);
            client().options.broadcastOptions();
        });
        t = run(Guns.M4, t + 5, false, true);
        at(t, () -> {
            client().options.mainHand().set(net.minecraft.world.entity.HumanoidArm.RIGHT);
            client().options.broadcastOptions();
        });
        t += 5;
        // Aborting a reload must leave no stale motion even on another copy of the same gun.
        at(t, () -> equip(Guns.M4, 0));
        at(t+6, AutoTestReload::reload);
        at(t+13, () -> {
            check("cancel setup", progress(.5f) >= 0);
            checkObserver();
            server(p -> p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY));
        });
        at(t+17, () -> equip(Guns.M4, 0));
        at(t+23, () -> {
            check("no stale motion on replacement", progress(.5f) < 0);
            client().setCameraEntity(client().player);
            client().options.setCameraType(CameraType.FIRST_PERSON);
            client().options.fov().set(70);
            hud(false);
            ModernArmory.LOGGER.info("[reload_pose] {} / {} checks passed", checks - failures, checks);
            finish();
        });
    }

    private static int run(GunDefinition gun, int start, boolean film, boolean tactical) {
        var spec = gun.spec();
        var stats = GunStats.of(spec, new GunAttachments(spec.defaultAttachments()));
        boolean tube = spec.feed() == Feed.TUBE;
        int loaded = tube ? stats.magazineSize() - 1 : tactical ? 1 : 0;
        int duration = tube ? 2 * stats.reloadTicks(false) : stats.reloadTicks(loaded == 0);
        int begin = start + 9;
        String id = gun.id() + (tactical ? "_left_tactical" : "");
        at(start, () -> equip(gun, loaded));
        at(begin, AutoTestReload::reload);
        at(begin + Math.min(6, duration / 3), () -> {
            float a = progress(.1f), b = progress(.9f);
            check(id + " interpolated progress " + a + " -> " + b, a >= 0 && b > a && b <= 1);
            check(id + " correct reload type", ReloadView.empty(client().player.getId()) == (loaded == 0));
            if (tactical) check(id + " left handed", client().player.getMainArm() == net.minecraft.world.entity.HumanoidArm.LEFT);
        });
        if (tube) at(begin + duration / 2 + 4, () -> {
            check(id + " second shell", progress(.5f) >= 0 && ReloadView.last(client().player.getId()));
        });
        if (film) {
            for (int i = 0; i <= duration + 8; i++) {
                String frame = "reload_pose_" + id + "_" + String.format(java.util.Locale.ROOT, "%03d", i);
                at(begin - 2 + i, () -> shot(frame));
            }
        } else {
            at(begin + duration / 2, () -> shot("reload_mid_" + id));
        }
        at(begin + duration + 8, () -> {
            var stack = client().player.getMainHandItem();
            check(id + " reloaded and settled", progress(.5f) < 0 && stack.is(ModItems.gun(gun))
                    && ModItems.gun(gun).ammo(stack) == spec.feed().capacity(stats.magazineSize(), loaded));
        });
        return begin + duration + 10;
    }

    /** Simulate a tracker joining mid-reload with a different entity age and selected slot. */
    private static void checkObserver() {
        var level = client().level;
        var local = client().player;
        var step = local.getExistingDataOrNull(ModPlayerData.RELOAD_STEP);
        if (step == null) return; // already failed the setup check
        var remote = new RemotePlayer(level, new GameProfile(UUID.randomUUID(), "ReloadTest"));
        remote.setId(1_000_001); // 26.3 normally assigns this from the spawn packet.
        remote.setPos(local.getX(), local.getY(), local.getZ());
        remote.tickCount = 4;
        remote.setItemInHand(InteractionHand.MAIN_HAND, local.getMainHandItem().copy());
        var buf = new RegistryFriendlyByteBuf(Unpooled.buffer(), level.registryAccess());
        level.addEntity(remote);
        try {
            ReloadStep.SYNC.write(buf, step, true);
            remote.setData(ModPlayerData.RELOAD_STEP, ReloadStep.SYNC.read(remote, buf, null));
            int id = remote.getId();
            var stack = remote.getMainHandItem();
            check("late tracker sees the same progress", ReloadView.progress(id, stack, .5f) == progress(.5f)
                    && ReloadView.empty(id) && ReloadView.entityId(stack) == id);
            check("ambiguous copies never pick another shooter", ReloadView.entityId(stack.copy()) == -1);
            remote.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.gun(Guns.M4)));
            check("same model with another instance cancels only observer", ReloadView.progress(id, stack, .5f) < 0
                    && progress(.5f) >= 0);
        } finally {
            buf.release();
            level.removeEntity(remote.getId(), Entity.RemovalReason.DISCARDED);
        }
    }

    private static void equip(GunDefinition gun, int rounds) {
        server(p -> {
            var item = ModItems.gun(gun);
            var stack = new ItemStack(item);
            item.setAmmo(stack, rounds);
            p.setItemInHand(InteractionHand.MAIN_HAND, stack);
        });
    }

    private static void reload() { server(p -> GunHandler.action(p, GunHandler.ACTION_RELOAD)); }

    private static float progress(float partial) {
        var p = client().player;
        return ReloadView.progress(p.getId(), p.getMainHandItem(), partial);
    }

    private static void server(Consumer<ServerPlayer> action) {
        var server = client().getSingleplayerServer();
        server.execute(() -> action.accept(server.getPlayerList().getPlayers().getFirst()));
    }

    private static Minecraft client() { return Minecraft.getInstance(); }
    private static void hud(boolean hidden) { setHudHidden(hidden); }

    private static void check(String label, boolean ok) {
        checks++;
        if (!ok) failures++;
        ModernArmory.LOGGER.info("[reload_pose] {} {}", label, ok ? "PASS" : "FAIL");
    }

    private AutoTestReload() {}
}
