package com.modernarmory.network;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.attachment.AttachmentSyncHandler;
import net.neoforged.neoforge.attachment.IAttachmentHolder;

/** Transient cosmetic state. Late observers receive elapsed time on their own entity clock. */
public record InspectStep(Player player, long instanceId, int slot, int startTick, int ticks) {
    public static InspectStep idle(IAttachmentHolder holder) {
        return new InspectStep((Player) holder, -1, -1, 0, 0);
    }

    public boolean active() {
        return player.isAlive() && !player.isSpectator() && player.tickCount - startTick < ticks;
    }

    public static final AttachmentSyncHandler<InspectStep> SYNC = new AttachmentSyncHandler<>() {
        @Override
        public void write(RegistryFriendlyByteBuf buf, InspectStep step, boolean initialSync) {
            buf.writeVarLong(step.instanceId);
            buf.writeVarInt(step.slot);
            buf.writeVarInt(step.player.tickCount - step.startTick);
            buf.writeVarInt(step.ticks);
        }

        @Override
        public InspectStep read(IAttachmentHolder holder, RegistryFriendlyByteBuf buf, InspectStep previous) {
            Player player = (Player) holder;
            return new InspectStep(player, buf.readVarLong(), buf.readVarInt(), player.tickCount - buf.readVarInt(),
                    buf.readVarInt());
        }
    };
}
