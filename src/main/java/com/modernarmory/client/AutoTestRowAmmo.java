package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.at;
import static com.modernarmory.client.AutoTest.cmd;

import java.util.function.Consumer;

import com.modernarmory.ModernArmory;
import com.modernarmory.gun.AmmoInventory;
import com.modernarmory.item.GunItem;
import com.modernarmory.server.GunHandler;

import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/** Run row_ammo with the matching turtsfun jar in runs/autotest/mods. */
final class AutoTestRowAmmo {
    static void script() {
        at(20, () -> {
            cmd("gamemode survival");
            cmd("clear @s");
            cmd("give @s turtsarmory:m4a1");
            cmd("give @s turtsfun:black_hole_talisman");
        });
        at(30, () -> onServer(player -> {
            Inventory inv = player.getInventory();
            int first = inv.getContainerSize();
            equip(player, inv.removeItem(1, 1));
            check("nine extra slots in Survival", !player.isCreative() && inv.getContainerSize() == first + 9);
            var rifle = player.getMainHandItem();
            var gun = (GunItem) rifle.getItem();
            gun.setAmmo(rifle, 0);
            inv.setItem(first, new ItemStack(gun.tracerAmmoItem(), 7));
            inv.setItem(first + 8, new ItemStack(gun.tracerAmmoItem(), 25));
            inv.setItem(Inventory.SLOT_OFFHAND, new ItemStack(gun.ammoItem(), 5));
        }));
        at(40, () -> checkClient(0, 32, false));
        at(42, AutoTestRowAmmo::reload);
        at(140, () -> checkClient(30, 2, true));
        at(142, () -> onServer(player -> {
            Inventory inv = player.getInventory();
            int first = inv.getContainerSize() - 9;
            check("reload spans the first and last slots", inv.getItem(first).isEmpty()
                    && inv.getItem(first + 8).getCount() == 2);
            var rifle = player.getMainHandItem();
            var gun = (GunItem) rifle.getItem();
            gun.setAmmo(rifle, 0);
            inv.setItem(35, new ItemStack(gun.ammoItem(), 3));
            inv.setItem(first, new ItemStack(gun.tracerAmmoItem(), 4));
            inv.setItem(first + 1, new ItemStack(gun.ammoItem(), 8));
        }));
        at(150, AutoTestRowAmmo::reload);
        at(250, () -> checkClient(11, 6, false));
        at(252, () -> onServer(player -> {
            Inventory inv = player.getInventory();
            check("regular rounds first, tracers and offhand untouched", inv.getItem(35).isEmpty()
                    && inv.getItem(inv.getContainerSize() - 8).isEmpty()
                    && inv.getItem(Inventory.SLOT_OFFHAND).getCount() == 5);
            equip(player, ItemStack.EMPTY);
        }));
        at(265, () -> checkClient(11, 6, false));
        at(270, AutoTest::finish);
    }

    private static void reload() {
        onServer(player -> GunHandler.action(player, GunHandler.ACTION_RELOAD));
    }

    private static void checkClient(int loaded, int carried, boolean tracer) {
        var player = Minecraft.getInstance().player;
        var rifle = player.getMainHandItem();
        var gun = (GunItem) rifle.getItem();
        check("client magazine " + loaded + ", reserve " + carried + ", tracer " + tracer,
                gun.ammo(rifle) == loaded && AmmoInventory.count(player.getInventory(), gun) == carried
                        && gun.loadedTracer(rifle) == tracer);
    }

    // Keep the test independent of turtsfun at compile time.
    private static void equip(ServerPlayer player, ItemStack stack) {
        try {
            Class.forName("com.turtsfun.talisman.Talismans").getMethod("set", ServerPlayer.class, int.class, ItemStack.class)
                    .invoke(null, player, 0, stack);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("row_ammo requires the matching turtsfun jar", e);
        }
    }

    private static void onServer(Consumer<ServerPlayer> action) {
        var server = Minecraft.getInstance().getSingleplayerServer();
        server.execute(() -> action.accept(server.getPlayerList().getPlayers().get(0)));
    }

    private static void check(String description, boolean passed) {
        ModernArmory.LOGGER.info("[autotest] row_ammo {} -> {}", description, passed ? "PASS" : "FAIL");
    }
}
