package com.modernarmory.mixin.client;

import com.mojang.blaze3d.platform.InputConstants;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Keep Minecraft's internal mouse state for scripted input. Neither grab nor release may warp the OS cursor. */
@Mixin(InputConstants.class)
abstract class AutoTestMouseMixin {
    @Inject(method = {"grabMouse", "releaseMouse"}, at = @At("HEAD"), cancellable = true)
    private static void modernarmory$skipTestCursor(CallbackInfo ci) {
        if (Boolean.getBoolean("modernarmory.autotest")) ci.cancel();
    }
}
