package com.modernarmory.client;

import com.modernarmory.ModernArmory;
import com.modernarmory.item.GunItem;
import net.minecraft.client.Minecraft;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.Items;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.common.NeoForge;

import static com.modernarmory.client.AutoTest.*;

/** Exercise the actual first-person renderer, including the hand-swap transition. */
final class AutoTestOffhand {
    private static boolean offGun, mainGun, mainItem, offItem, extraArms;

    private static void observe(RenderHandEvent event) {
        boolean off = event.getHand() == InteractionHand.OFF_HAND;
        if (event.getItemStack().getItem() instanceof GunItem) {
            if (off) {
                offGun = true;
                extraArms |= !event.isCanceled();
            } else mainGun |= !event.isCanceled();
        } else if (!event.isCanceled()) {
            if (off && event.getItemStack().is(Items.TORCH)) offItem = true;
            if (!off && event.getItemStack().is(Items.APPLE)) mainItem = true;
        }
    }

    static void script() {
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, true, AutoTestOffhand::observe);
        at(20, () -> {
            cmd("gamerule minecraft:send_command_feedback false");
            cmd("gamemode survival");
            cmd("item replace entity @s weapon.mainhand with minecraft:apple");
            cmd("item replace entity @s weapon.offhand with turtsarmory:m4");
        });
        at(40, () -> shot("offhand_gun"));
        at(42, () -> {
            var player = Minecraft.getInstance().player;
            boolean ok = offGun && !extraArms && mainItem && player.getOffhandItem().getItem() instanceof GunItem;
            ModernArmory.LOGGER.info("[autotest] offhand gun stored, only normal item drawn -> {}", ok ? "PASS" : "FAIL");
            cmd("item replace entity @s weapon.offhand with minecraft:torch");
        });
        at(59, () -> shot("offhand_torch"));
        at(61, () -> {
            cmd("item replace entity @s weapon.offhand with air");
            cmd("item replace entity @s weapon.mainhand with turtsarmory:m4");
        });
        at(80, () -> {
            shot("mainhand_gun");
            ModernArmory.LOGGER.info("[autotest] main hand gun and normal offhand both render -> {}", mainGun && offItem ? "PASS" : "FAIL");
        });
        at(85, AutoTest::finish);
    }
}
