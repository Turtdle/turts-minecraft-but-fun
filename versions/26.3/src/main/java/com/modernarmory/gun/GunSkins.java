package com.modernarmory.gun;

import com.google.gson.Gson;
import com.modernarmory.item.GunItem;
import com.modernarmory.registry.ModDataComponents;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import net.minecraft.world.item.ItemStack;

/** A finish belongs to the weapon. Only known pairs may select a texture or icon resource. */
public final class GunSkins {
    private record Catalog(Map<String, Finish> skins) {}
    public record Finish(List<String> guns, int frames, int ticksPerFrame,
                         int patterns, List<Integer> blue, List<Integer> gold) {
        public String gem(int number) {
            if (blue != null && blue.contains(number)) return "blue";
            if (gold != null && gold.contains(number)) return "gold";
            return "";
        }
    }
    private static final Catalog CATALOG = load();

    private static Catalog load() {
        try (var input = GunSkins.class.getResourceAsStream("/data/turtsarmory/gun_skins.json")) {
            if (input == null) throw new IllegalStateException("Missing gun_skins.json");
            return new Gson().fromJson(new InputStreamReader(input, StandardCharsets.UTF_8), Catalog.class);
        } catch (java.io.IOException e) {
            throw new IllegalStateException("Cannot load gun_skins.json", e);
        }
    }

    public static Finish finish(String id) {
        return CATALOG.skins().get(id);
    }

    public static boolean supports(ItemStack stack, String id) {
        Finish skin = finish(id);
        return skin != null && stack.getItem() instanceof GunItem gun && skin.guns().contains(gun.gunId());
    }

    public static String id(ItemStack stack) {
        String id = stack.get(ModDataComponents.GUN_SKIN.get());
        return id != null && supports(stack, id) ? id : "";
    }

    public static int pattern(ItemStack stack) {
        Finish skin = finish(id(stack));
        if (skin == null || skin.patterns() == 0) return 0;
        int number = stack.getOrDefault(ModDataComponents.GUN_PATTERN.get(), 1);
        return number > 0 && number <= skin.patterns() ? number : 1;
    }

    public static String gem(ItemStack stack) {
        int number = pattern(stack);
        return number == 0 ? "" : finish(id(stack)).gem(number);
    }

    public static List<String> options(ItemStack stack) {
        return CATALOG.skins().keySet().stream().filter(s -> supports(stack, s))
                .map(s -> s.equals("pearl") ? "printstream" : s).toList();
    }

    /** Applying or removing a finish preserves ammo, modes, attachments and custom names. */
    public static boolean apply(ItemStack stack, String id) {
        if (!(stack.getItem() instanceof GunItem) || id == null) return false;
        if (!id.isEmpty() && !supports(stack, id)) return false;
        if (id.isEmpty()) stack.remove(ModDataComponents.GUN_SKIN.get());
        else {
            if (id.equals(id(stack))) return true;
            stack.set(ModDataComponents.GUN_SKIN.get(), id);
        }
        stack.remove(ModDataComponents.GUN_PATTERN.get());
        if (!id.isEmpty() && finish(id).patterns() > 0) {
            int roll = java.util.concurrent.ThreadLocalRandom.current().nextInt(finish(id).patterns()) + 1;
            stack.set(ModDataComponents.GUN_PATTERN.get(), roll);
        }
        return true;
    }

    private GunSkins() {}
}
