package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.at;

import java.nio.file.Files;

import com.modernarmory.LegacyId;
import com.modernarmory.ModernArmory;
import com.modernarmory.registry.ModDataComponents;
import com.modernarmory.registry.ModEntities;
import com.modernarmory.registry.ModPlayerData;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Old worlds still load after the id changed from modernarmory to turtsarmory ("legacyid" section): an item saved as
 * modernarmory:m4 with a modernarmory:attachments component reads back as a turtsarmory M4 with its red dot, and
 * the old entity and player-data ids resolve to the new ones. The old config file was carried over too.
 */
final class AutoTestLegacyId {
    static final int LENGTH = 12;

    static void script(int t0) {
        at(t0 + 4, () -> {
            var server = net.minecraft.client.Minecraft.getInstance().getSingleplayerServer();
            server.execute(() -> {
                CompoundTag optics = new CompoundTag();
                optics.putString("OPTIC", "red_dot");
                CompoundTag components = new CompoundTag();
                components.put(LegacyId.MODID + ":attachments", optics);
                CompoundTag saved = new CompoundTag();
                saved.putString("id", LegacyId.MODID + ":m4");
                saved.putInt("count", 1);
                saved.put("components", components);
                ItemStack stack = ItemStack.CODEC.parse(server.registryAccess().createSerializationContext(NbtOps.INSTANCE), saved)
                        .result().orElse(ItemStack.EMPTY);
                var attachments = stack.get(ModDataComponents.ATTACHMENTS.get());
                boolean item = BuiltInRegistries.ITEM.getKey(stack.getItem()).equals(ModernArmory.id("m4"));
                boolean optic = attachments != null
                        && "red_dot".equals(attachments.slots().get(com.modernarmory.attachment.AttachmentType.OPTIC));
                boolean entity = EntityType.byString(LegacyId.MODID + ":drone").orElse(null) == ModEntities.DRONE.get();
                boolean mastery = NeoForgeRegistries.ATTACHMENT_TYPES.get(ResourceLocation.fromNamespaceAndPath(LegacyId.MODID, "gun_mastery"))
                        == ModPlayerData.MASTERY.get();
                var config = FMLPaths.CONFIGDIR.get();
                boolean hadOld = Files.exists(config.resolve(LegacyId.MODID + "-common.toml"));
                boolean carried = !hadOld || Files.exists(config.resolve(ModernArmory.MODID + "-common.toml"));
                boolean ok = item && optic && entity && mastery && carried;
                ModernArmory.LOGGER.info("[autotest] legacy ids: modernarmory:m4 -> {} (red dot {}), drone {}, mastery {}, "
                        + "old config {} carried over {} -> {}", BuiltInRegistries.ITEM.getKey(stack.getItem()), optic, entity,
                        mastery, hadOld, carried, ok ? "PASS" : "FAIL");
            });
        });
    }

    private AutoTestLegacyId() {}
}
