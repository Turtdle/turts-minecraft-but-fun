package com.modernarmory;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Until 1.2.0 the mod id was "modernarmory". Worlds, items and config files from then still use it, so every registered
 * thing answers to its old id too ("modernarmory:m4" loads as "turtsarmory:m4", attachments and mastery included), and
 * the old config files are carried over the first time.
 */
public final class LegacyId {
    public static final String MODID = "modernarmory";

    /** Aliases every entry of these registers from its old id, just before the first registry is filled. */
    static void aliasAll(IEventBus modEventBus, List<DeferredRegister<?>> registers) {
        boolean[] done = {false};
        modEventBus.addListener(EventPriority.HIGHEST, (RegisterEvent event) -> {
            if (done[0]) return;
            done[0] = true;
            for (DeferredRegister<?> register : registers)
                for (DeferredHolder<?, ?> entry : register.getEntries())
                    register.addAlias(ResourceLocation.fromNamespaceAndPath(MODID, entry.getId().getPath()), entry.getId());
        });
    }

    /** Copies config/modernarmory-*.toml to config/turtsarmory-*.toml where the new file doesn't exist yet. */
    public static void migrateConfigs() {
        Path dir = FMLPaths.CONFIGDIR.get();
        try (var files = Files.list(dir)) {
            for (Path old : files.toList()) {
                String name = old.getFileName().toString();
                if (!name.startsWith(MODID + "-") || !name.endsWith(".toml")) continue;
                Path now = dir.resolve(ModernArmory.MODID + name.substring(MODID.length()));
                if (Files.notExists(now)) {
                    Files.copy(old, now);
                    ModernArmory.LOGGER.info("Carried over {} as {}", name, now.getFileName());
                }
            }
        } catch (IOException e) {
            ModernArmory.LOGGER.warn("Could not carry over the old config files", e);
        }
    }

    private LegacyId() {}
}
