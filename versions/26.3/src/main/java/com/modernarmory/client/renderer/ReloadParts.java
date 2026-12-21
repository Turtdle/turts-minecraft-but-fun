package com.modernarmory.client.renderer;

import java.util.HashMap;
import java.util.Map;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.modernarmory.ModernArmory;
import com.modernarmory.client.ReloadView;
import com.modernarmory.item.GunAnimations;

import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemStack;

/**
 * The item controller starts when the gun is first drawn, even if the shooter is halfway
 * through a reload. Sample the gun's existing part tracks at the same normalized time as
 * the player's hands, including mastery, attachment speed, and individual tube steps.
 * Only the player poses the root in third person. The arm meshes belong to first person.
 */
final class ReloadParts {
    private record Key(float time, float x, float y, float z, String easing) {}
    private record Track(Key[] position, Key[] rotation) {}
    private static final Key[] NONE = {};
    private static final Key ZERO = new Key(0, 0, 0, 0, "");
    private static final Track REST = new Track(NONE, NONE);

    record Frame(Map<String, Track> tracks, float progress) {
        boolean affects(String bone) { return tracks.containsKey(bone); }

        void apply(String bone, Transform translate, Transform rotate) {
            var track = tracks.get(bone);
            // The avatar's rigid support arm reaches less far than the free FP hands.
            // Keep the full travel on belt boxes, whose handle sits higher than the box.
            if (bone.equals("magazine") && !tracks.containsKey("feed_cover"))
                sample(track.position, progress, (x, y, z) -> translate.set(x, y * .81f, z));
            else sample(track.position, progress, translate);
            sample(track.rotation, progress, rotate);
        }
    }

    @FunctionalInterface
    interface Transform { void set(float x, float y, float z); }

    private final String model;
    private Map<String, Track> partial, empty, rest;

    ReloadParts(String model) { this.model = model; }

    Frame frame(ItemStack stack, int shooter, float partialTick, boolean triggered) {
        float progress = shooter < 0 ? -1 : ReloadView.progress(shooter, stack, partialTick);
        // A cancelled or shortened reload can leave the original GeckoLib clip
        // playing. Mask only that clip, never e.g. the next shot or draw.
        if (progress < 0 && !triggered) return null;
        if (rest == null) load();
        if (rest.isEmpty()) return null;
        if (progress < 0) return new Frame(rest, 0);
        return new Frame(ReloadView.empty(shooter) ? empty : partial, progress);
    }

    private void load() {
        var id = ModernArmory.id("geckolib/animations/item/" + model + ".animation.json");
        try (var reader = Minecraft.getInstance().getResourceManager().getResourceOrThrow(id).openAsReader()) {
            var clips = JsonParser.parseReader(reader).getAsJsonObject().getAsJsonObject("animations");
            partial = read(clips.getAsJsonObject(GunAnimations.RELOAD));
            empty = read(clips.getAsJsonObject(GunAnimations.RELOAD_EMPTY));
            rest = new HashMap<>();
            rest.put("root", REST);
            partial.keySet().forEach(name -> rest.put(name, REST));
            empty.keySet().forEach(name -> rest.put(name, REST));
            rest.forEach(partial::putIfAbsent);
            rest.forEach(empty::putIfAbsent);
        } catch (Exception e) {
            ModernArmory.LOGGER.warn("Using standard item animation for {}", id, e);
            rest = Map.of();
        }
    }

    private static Map<String, Track> read(JsonObject clip) {
        var result = new HashMap<String, Track>();
        float duration = clip.get("animation_length").getAsFloat();
        clip.getAsJsonObject("bones").entrySet().forEach(entry -> {
            String name = entry.getKey();
            if (name.equals("root") || name.endsWith("_arm")) return;
            JsonObject bone = entry.getValue().getAsJsonObject();
            result.put(name, new Track(keys(bone.getAsJsonObject("position"), duration, false),
                    keys(bone.getAsJsonObject("rotation"), duration, true)));
        });
        return result;
    }

    // modelgen writes chronological keys, either bare vectors or eased vectors.
    private static Key[] keys(JsonObject track, float duration, boolean rotation) {
        if (track == null) return NONE;
        Key[] keys = new Key[track.size()];
        int i = 0;
        for (var entry : track.entrySet()) {
            var key = entry.getValue();
            var vector = key.isJsonArray() ? key.getAsJsonArray() : key.getAsJsonObject().getAsJsonArray("vector");
            String easing = key.isJsonArray() ? "" : key.getAsJsonObject().get("easing").getAsString();
            float x = vector.get(0).getAsFloat(), y = vector.get(1).getAsFloat(), z = vector.get(2).getAsFloat();
            if (rotation) {
                x = (float)Math.toRadians(-x);
                y = (float)Math.toRadians(-y);
                z = (float)Math.toRadians(z);
            }
            keys[i++] = new Key(Float.parseFloat(entry.getKey()) / duration, x, y, z, easing);
        }
        return keys;
    }

    private static void sample(Key[] keys, float t, Transform transform) {
        Key a = ZERO;
        for (Key b : keys) {
            if (t < b.time) {
                float u = (t - a.time) / (b.time - a.time);
                float f = switch (b.easing) {
                    case "step" -> 0;
                    case "easeInQuad" -> u * u;
                    case "easeOutQuad" -> u * (2 - u);
                    case "easeInOutSine" -> (float)(0.5 - 0.5 * Math.cos(Math.PI * u));
                    default -> u;
                };
                transform.set(a.x + (b.x - a.x) * f, a.y + (b.y - a.y) * f, a.z + (b.z - a.z) * f);
                return;
            }
            a = b;
        }
        transform.set(a.x, a.y, a.z);
    }
}
