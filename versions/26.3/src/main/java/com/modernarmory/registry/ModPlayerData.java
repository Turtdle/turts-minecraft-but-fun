package com.modernarmory.registry;

import com.modernarmory.ModernArmory;
import com.modernarmory.mastery.GunMasteryData;
import com.modernarmory.network.InspectStep;
import com.modernarmory.network.ReloadStep;

import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/** Data stored on players (NeoForge data attachments; unrelated to gun attachments). */
public final class ModPlayerData {
    public static final DeferredRegister<AttachmentType<?>> TYPES =
            DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, ModernArmory.MODID);

    /** Gun mastery XP per gun type; saved with the player and kept on death. */
    public static final java.util.function.Supplier<AttachmentType<GunMasteryData>> MASTERY = TYPES.register("gun_mastery",
            () -> AttachmentType.builder(() -> GunMasteryData.EMPTY)
                    // 26.x: serialize() takes a MapCodec (or an IAttachmentSerializer), so the xp map is stored under "xp"
                    .serialize(GunMasteryData.CODEC.fieldOf("xp")).copyOnDeath().build());

    /** A jam follows the shooter across weapon swaps. The server and client use the same expiry tick. */
    public static final java.util.function.Supplier<AttachmentType<Long>> JAM_UNTIL = TYPES.register("jam_until",
            () -> AttachmentType.builder(() -> 0L).serialize(com.mojang.serialization.Codec.LONG.fieldOf("end"))
                    .sync(net.minecraft.network.codec.ByteBufCodecs.VAR_LONG).build());

    /** Absolute start keeps growth synchronized when another player comes into view mid-jam. */
    public static final java.util.function.Supplier<AttachmentType<Long>> JAM_START = TYPES.register("jam_start",
            () -> AttachmentType.builder(() -> 0L).serialize(com.mojang.serialization.Codec.LONG.fieldOf("start"))
                    .sync(net.minecraft.network.codec.ByteBufCodecs.VAR_LONG).build());

    public static boolean jammed(net.minecraft.world.entity.player.Player player) {
        Long end = player.getExistingDataOrNull(JAM_UNTIL);
        return end != null && player.level().getGameTime() < end;
    }

    /** Only while reloading. NeoForge syncs changes to the shooter and tracking players. */
    public static final java.util.function.Supplier<AttachmentType<ReloadStep>> RELOAD_STEP = TYPES.register("reload_step",
            () -> AttachmentType.builder(ReloadStep::idle).sync(ReloadStep.SYNC).build());

    public static final java.util.function.Supplier<AttachmentType<InspectStep>> INSPECT = TYPES.register("inspect",
            () -> AttachmentType.builder(InspectStep::idle).sync(InspectStep.SYNC).build());

    private ModPlayerData() {}
}
