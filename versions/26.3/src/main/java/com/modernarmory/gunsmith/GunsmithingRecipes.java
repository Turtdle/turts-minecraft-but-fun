package com.modernarmory.gunsmith;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.modernarmory.ModernArmory;
import com.modernarmory.gun.GunDefinition;
import com.modernarmory.gun.Guns;
import com.modernarmory.registry.ModItems;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.crafting.Ingredient;

/**
 * Everything the Gunsmith Table makes, in the order its list shows them: every catalog gun (Guns.all, its
 * model's blueprint), then every attachment, then every kind of ammo (one shared blueprint: redstone, any
 * plant and copper make 8 rounds; tracers follow their ball round). Guns, attachments and ammo are made only
 * here; grenades, armour and drones stay ordinary crafting recipes.
 *
 * <p>The blueprints come from data/turtsarmory/gunsmithing/blueprints.json inside the mod jar (written by
 * tools/datagen/gunsmithing.py). Client and server read the same file, so a recipe's place in this list is
 * the same on both and the menu passes it as the index.
 */
public final class GunsmithingRecipes {
    /** Working time of a gun: 15 s at the table. Attachments are made at once. */
    public static final int GUN_TICKS = 15 * 20;
    private static final String FILE = "/data/turtsarmory/gunsmithing/blueprints.json";
    private static List<Blueprint> all;
    private static Map<Character, String> labels = Map.of();

    /** The list (built on first use, after the items exist). */
    public static synchronized List<Blueprint> all() {
        if (all == null) all = Collections.unmodifiableList(load());
        return all;
    }

    public static Blueprint get(int index) {
        List<Blueprint> list = all();
        return index >= 0 && index < list.size() ? list.get(index) : null;
    }

    /** Index of the blueprint for item id {@code id}, or -1. */
    public static int indexOf(String id) {
        List<Blueprint> list = all();
        for (int i = 0; i < list.size(); i++) if (list.get(i).id().equals(id)) return i;
        return -1;
    }

    /** What a cell of {@code letter} is called when it takes any of several items ("Any plant"), or null. */
    public static String label(char letter) {
        all();
        return labels.get(letter);
    }

    /** The number of guns at the head of the list (the rest are attachments and ammo). */
    public static int gunCount() {
        int n = 0;
        for (Blueprint b : all()) if (b.ticks() > 0) n++;
        return n;
    }

    private static List<Blueprint> load() {
        JsonObject json;
        try (Reader r = new InputStreamReader(GunsmithingRecipes.class.getResourceAsStream(FILE), StandardCharsets.UTF_8)) {
            json = JsonParser.parseReader(r).getAsJsonObject();
        } catch (Exception e) {
            throw new IllegalStateException("Gunsmith Table blueprints missing: " + FILE, e);
        }
        Map<Character, Ingredient> key = new LinkedHashMap<>();
        for (var e : json.getAsJsonObject("key").entrySet()) key.put(e.getKey().charAt(0), ingredient(e.getValue().getAsString()));
        Map<Character, String> names = new LinkedHashMap<>();
        for (var e : json.getAsJsonObject("labels").entrySet()) names.put(e.getKey().charAt(0), e.getValue().getAsString());
        labels = names;
        JsonObject guns = json.getAsJsonObject("guns"), atts = json.getAsJsonObject("attachments");
        List<Blueprint> out = new ArrayList<>();
        for (GunDefinition def : Guns.all()) {
            JsonArray rows = guns.has(def.modelId()) ? guns.getAsJsonArray(def.modelId()) : null;
            if (rows == null) ModernArmory.LOGGER.warn("Gunsmith Table: no blueprint for gun {} (model {})", def.id(), def.modelId());
            else out.add(new Blueprint(def.id(), () -> ModItems.gun(def), GUN_TICKS, 1, cells(rows), key));
        }
        for (var e : ModItems.ATTACHMENTS.entrySet()) {
            JsonArray rows = atts.has(e.getKey()) ? atts.getAsJsonArray(e.getKey()) : null;
            if (rows == null) ModernArmory.LOGGER.warn("Gunsmith Table: no blueprint for attachment {}", e.getKey());
            else out.add(new Blueprint(e.getKey(), e.getValue(), 0, 1, cells(rows), key));
        }
        JsonObject ammo = json.getAsJsonObject("ammo");
        int count = ammo.get("count").getAsInt();
        char[] round = cells(ammo.getAsJsonArray("rows"));
        for (var e : ModItems.ammo().entrySet()) {
            out.add(new Blueprint(e.getValue().getId().getPath(), e.getValue(), 0, count, round, key));
            var tracer = ModItems.tracerAmmo().get(e.getKey());
            if (tracer != null) out.add(new Blueprint(tracer.getId().getPath(), tracer, 0, count, round, key));
        }
        return out;
    }

    /** "minecraft:iron_ingot", or "#minecraft:planks" for any item of a tag. */
    private static Ingredient ingredient(String id) {
        if (id.startsWith("#")) return Ingredient.of(BuiltInRegistries.ITEM.getOrThrow(TagKey.create(Registries.ITEM, Identifier.parse(id.substring(1)))));
        return Ingredient.of(BuiltInRegistries.ITEM.getValue(Identifier.parse(id)));
    }

    private static char[] cells(JsonArray rows) {
        char[] cells = new char[Blueprint.CELLS];
        java.util.Arrays.fill(cells, '.');
        for (int y = 0; y < Math.min(rows.size(), Blueprint.SIZE); y++) {
            String row = rows.get(y).getAsString();
            for (int x = 0; x < Math.min(row.length(), Blueprint.SIZE); x++) cells[y * Blueprint.SIZE + x] = row.charAt(x);
        }
        return cells;
    }

    private GunsmithingRecipes() {}
}
