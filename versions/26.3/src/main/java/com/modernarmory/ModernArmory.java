package com.modernarmory;

import org.slf4j.Logger;

import com.modernarmory.registry.ModBlocks;
import com.modernarmory.registry.ModCreativeTabs;
import com.modernarmory.registry.ModMenus;
import com.modernarmory.registry.ModDataComponents;
import com.modernarmory.registry.ModEntities;
import com.modernarmory.registry.ModItems;
import com.modernarmory.registry.ModPlayerData;
import com.modernarmory.registry.ModSounds;
import com.mojang.logging.LogUtils;

import java.util.List;

import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(ModernArmory.MODID)
public class ModernArmory {
    public static final String MODID = "turtsarmory";
    public static final Logger LOGGER = LogUtils.getLogger();

    public ModernArmory(IEventBus modEventBus, ModContainer modContainer) {
        List<DeferredRegister<?>> registers = List.of(ModDataComponents.COMPONENTS, ModBlocks.BLOCKS,
                com.modernarmory.registry.ModBlockEntities.BLOCK_ENTITIES, ModItems.ITEMS, ModMenus.MENUS, ModEntities.ENTITIES,
                ModSounds.SOUNDS, ModPlayerData.TYPES, ModCreativeTabs.TABS);
        registers.forEach(r -> r.register(modEventBus));
        LegacyId.aliasAll(modEventBus, registers);
        LegacyId.migrateConfigs();
        modContainer.registerConfig(ModConfig.Type.LOCAL, Config.SPEC);
    }

    // 26.x renamed ResourceLocation to Identifier.
    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MODID, path);
    }
}
