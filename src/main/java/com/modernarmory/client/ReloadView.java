package com.modernarmory.client;

import com.modernarmory.item.GunAnimations;
import com.modernarmory.item.GunItem;
import com.modernarmory.network.ReloadStep;
import com.modernarmory.registry.ModPlayerData;

import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.animatable.GeoItem;

/** Read the shooter's synced step at render time. No global reload clock or cached player IDs. */
public final class ReloadView {
    private ReloadView() {}

    private static ReloadStep step(int entityId) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || !(mc.level.getEntity(entityId) instanceof Player player)
                || !player.isAlive() || player.isSpectator()) return null;
        var step = player.getExistingDataOrNull(ModPlayerData.RELOAD_STEP);
        if (step == null || player.tickCount - step.startTick() >= step.ticks()) return null;
        if (player == mc.player && player.getInventory().selected != step.slot()) return null;
        ItemStack held = player.getMainHandItem();
        return held.getItem() instanceof GunItem && GunAnimations.hasId(held)
                && GeoItem.getId(held) == step.instanceId() ? step : null;
    }

    /** Item-only renderers may receive a copied stack. Prefer identity and reject ambiguous copies. */
    public static int entityId(ItemStack stack) {
        var level = Minecraft.getInstance().level;
        if (level == null || !(stack.getItem() instanceof GunItem) || !GunAnimations.hasId(stack)) return -1;
        long instanceId = GeoItem.getId(stack);
        int match = -1;
        for (Player player : level.players()) {
            var held = player.getMainHandItem();
            if (held == stack) return player.getId();
            if (held.getItem() == stack.getItem() && GunAnimations.hasId(held) && GeoItem.getId(held) == instanceId)
                match = match == -1 ? player.getId() : -2;
        }
        return match < 0 ? -1 : match;
    }

    /** Returns -1 when inactive, otherwise the fraction of this specific reload step. */
    public static float progress(int entityId, ItemStack gun, float partialTick) {
        var step = step(entityId);
        if (step == null || !GunAnimations.hasId(gun) || GeoItem.getId(gun) != step.instanceId()) return -1;
        return Math.clamp((step.player().tickCount - step.startTick() + partialTick) / step.ticks(), 0f, 1f);
    }

    public static boolean empty(int entityId) {
        var step = step(entityId);
        return step != null && step.empty();
    }

    public static boolean first(int entityId) {
        var step = step(entityId);
        return step == null || step.first();
    }

    public static boolean last(int entityId) {
        var step = step(entityId);
        return step == null || step.last();
    }
}
