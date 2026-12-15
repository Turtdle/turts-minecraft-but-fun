package com.modernarmory.mixin.client;

import com.mojang.blaze3d.platform.Window;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Prevent SDL from focusing the hidden test window or confining the pointer. */
@Mixin(Window.class)
abstract class AutoTestWindowMixin {
    @ModifyArg(method = "createWindow", at = @At(value = "INVOKE",
            target = "Lcom/mojang/renderpearl/api/device/GpuBackend;createWindow(Ljava/lang/String;IIJ)J"), index = 3)
    private long modernarmory$unfocusedTestWindow(long flags) {
        // SDL_WINDOW_NOT_FOCUSABLE. LWJGL SDL is only on the runtime classpath.
        return Boolean.getBoolean("modernarmory.autotest") ? flags | 0x80000000L : flags;
    }

    @Inject(method = "updateWindowMouseGrab", at = @At("HEAD"), cancellable = true)
    private void modernarmory$skipTestConfinement(CallbackInfo ci) {
        if (Boolean.getBoolean("modernarmory.autotest")) ci.cancel();
    }
}
