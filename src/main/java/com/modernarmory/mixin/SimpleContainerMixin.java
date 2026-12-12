package com.modernarmory.mixin;

import org.spongepowered.asm.mixin.Mixin;

import com.modernarmory.item.BigStacks;

import net.minecraft.world.SimpleContainer;

/**
 * Slots of simple containers (the ender chest, menus' own slots) hold up to {@link BigStacks#MAX} (Container's default is 99), so ammo stacks to 999 there;
 * every other item still stops at its own max stack size.
 */
@Mixin(SimpleContainer.class)
public abstract class SimpleContainerMixin {
    /** Overrides Container.getMaxStackSize() (SimpleContainer doesn't declare it). */
    public int getMaxStackSize() {
        return BigStacks.MAX;
    }
}
