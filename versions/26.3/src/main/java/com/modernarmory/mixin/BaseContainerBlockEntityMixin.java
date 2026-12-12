package com.modernarmory.mixin;

import org.spongepowered.asm.mixin.Mixin;

import com.modernarmory.item.BigStacks;

import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;

/**
 * Slots of block containers (chests, barrels, shulker boxes, hoppers...) hold up to {@link BigStacks#MAX} (Container's default is 99), so ammo stacks to 999 there;
 * every other item still stops at its own max stack size.
 */
@Mixin(BaseContainerBlockEntity.class)
public abstract class BaseContainerBlockEntityMixin {
    /** Overrides Container.getMaxStackSize() (BaseContainerBlockEntity doesn't declare it). */
    public int getMaxStackSize() {
        return BigStacks.MAX;
    }
}
