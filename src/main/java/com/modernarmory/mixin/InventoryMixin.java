package com.modernarmory.mixin;

import org.spongepowered.asm.mixin.Mixin;

import com.modernarmory.item.BigStacks;

import net.minecraft.world.entity.player.Inventory;

/**
 * Slots of the player's inventory hold up to {@link BigStacks#MAX} (Container's default is 99), so ammo stacks to 999 there;
 * every other item still stops at its own max stack size.
 */
@Mixin(Inventory.class)
public abstract class InventoryMixin {
    /** Overrides Container.getMaxStackSize() (Inventory doesn't declare it). */
    public int getMaxStackSize() {
        return BigStacks.MAX;
    }
}
