package com.modernarmory.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

import com.modernarmory.item.BigStacks;

import net.minecraft.util.ExtraCodecs;

/**
 * Minecraft checks an item's max stack size and every saved stack's count against intRange(1, 99); up to 99 is
 * raised to {@link BigStacks#MAX}, so a stack of 999 rounds is valid and survives saving.
 */
@Mixin(ExtraCodecs.class)
public abstract class ExtraCodecsMixin {
    @ModifyVariable(method = "intRange", at = @At("HEAD"), argsOnly = true, ordinal = 1)
    private static int turtsarmory$bigStacks(int max) {
        return max == 99 ? BigStacks.MAX : max;
    }
}
