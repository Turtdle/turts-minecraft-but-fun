package com.modernarmory.network;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.attachment.AttachmentSyncHandler;
import net.neoforged.neoforge.attachment.IAttachmentHolder;

/**
 * One server-timed magazine, belt, cylinder or shell. The player's age at a given instant differs
 * between server, shooter and observers. Send elapsed ticks relative to each recipient's clock so
 * someone who starts tracking mid-reload also sees the correct step without per-tick messages.
 */
public record ReloadStep(Player player, long instanceId, int slot, int startTick, int ticks,
                         boolean empty, boolean first, boolean last) {
    public static ReloadStep idle(IAttachmentHolder holder) {
        return new ReloadStep((Player) holder, -1, -1, 0, 0, false, true, true);
    }

    public static final AttachmentSyncHandler<ReloadStep> SYNC = new AttachmentSyncHandler<>() {
        @Override
        public void write(RegistryFriendlyByteBuf buf, ReloadStep step, boolean initialSync) {
            buf.writeVarLong(step.instanceId);
            buf.writeVarInt(step.slot);
            buf.writeVarInt(step.player.tickCount - step.startTick);
            buf.writeVarInt(step.ticks);
            buf.writeBoolean(step.empty);
            buf.writeBoolean(step.first);
            buf.writeBoolean(step.last);
        }

        @Override
        public ReloadStep read(IAttachmentHolder holder, RegistryFriendlyByteBuf buf, ReloadStep previous) {
            Player player = (Player) holder;
            return new ReloadStep(player, buf.readVarLong(), buf.readVarInt(), player.tickCount - buf.readVarInt(),
                    buf.readVarInt(), buf.readBoolean(), buf.readBoolean(), buf.readBoolean());
        }
    };
}
