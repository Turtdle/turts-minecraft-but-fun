package com.modernarmory.gun;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

import com.google.gson.Gson;

/** Model-space camera targets and timing shared by both perspectives and the server. */
public record InspectClip(int ticks, float[] focus, float[][] keys, Map<String, float[][]> rollDegrees) {
    public InspectClip {
        if (rollDegrees == null) rollDegrees = Map.of();
    }

    private static final Map<String, InspectClip> CLIPS = load();

    private static Map<String, InspectClip> load() {
        var clips = new HashMap<String, InspectClip>();
        try (var reader = new InputStreamReader(InspectClip.class.getResourceAsStream(
                "/assets/turtsarmory/inspect.json"), StandardCharsets.UTF_8)) {
            var gson = new Gson();
            var json = com.google.gson.JsonParser.parseReader(reader).getAsJsonObject();
            json.entrySet().forEach(e -> {
                if (!e.getKey().startsWith("_")) clips.put(e.getKey(), gson.fromJson(e.getValue(), InspectClip.class));
            });
            return Map.copyOf(clips);
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read inspect animations", e);
        }
    }

    public static InspectClip of(GunSpec spec) {
        return CLIPS.get(spec.feed() == Feed.CYLINDER ? "REVOLVER" : spec.category().name());
    }
}
