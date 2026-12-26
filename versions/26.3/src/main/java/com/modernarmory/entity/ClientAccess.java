package com.modernarmory.entity;

import net.minecraft.world.entity.player.Player;
import net.neoforged.fml.loading.FMLEnvironment;

/** Safe access to the local player from common code (returns null on a dedicated server). */
final class ClientAccess {
    static Player localPlayer() {
        if (!FMLEnvironment.getDist().isClient()) return null;
        return com.modernarmory.client.ClientState.localPlayer();
    }

    /** Muzzle-minus-eye offset for this bullet's tracer (client only; see client.TracerOrigin). */
    static net.minecraft.world.phys.Vec3 tracerOffset(net.minecraft.world.entity.Entity shooter, net.minecraft.world.phys.Vec3 dir) {
        if (!FMLEnvironment.getDist().isClient()) return net.minecraft.world.phys.Vec3.ZERO;
        return com.modernarmory.client.TracerOrigin.offset(shooter, dir);
    }

    /** Adds a client-only predicted bullet to the client world (client.ShotPredictor). */
    static void addPredicted(net.minecraft.world.entity.Entity bullet) {
        if (FMLEnvironment.getDist().isClient()) com.modernarmory.client.ShotPredictor.addPredicted(bullet);
    }

    /** Someone else's gun fired a bullet that has just arrived here: its spent case (client.Casings). */
    static void gunShot(net.minecraft.world.entity.Entity shooter) {
        if (FMLEnvironment.getDist().isClient()) com.modernarmory.client.Casings.onBullet(shooter);
    }

    private ClientAccess() {}
}
