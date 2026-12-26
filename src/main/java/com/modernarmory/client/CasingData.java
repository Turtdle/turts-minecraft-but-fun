package com.modernarmory.client;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.modernarmory.gun.FireMode;
import com.modernarmory.item.GunItem;

import net.minecraft.world.item.ItemStack;

/**
 * Every number behind the ejected cartridge cases ({@link Casings}): sizes, flight, lifetime, limits. They live in ONE
 * file, {@value #RESOURCE}, which tools/texgen/casing_textures.py and casing_preview.py read too.
 */
final class CasingData {
    static final String RESOURCE = "/assets/turtsarmory/casings.json";

    /** One kind of case ({@code cases}); lengths in millimetres, as in the file. The id is the cartridge's, or "link". */
    record Kind(String id, int row, double length, double base, double shoulder, double neck, double shoulderAt,
                double neckAt, double rim, int sides) {}

    /** How a gun throws its cases: m/s to its right, up and back, and the random spread on each. */
    record Toss(double right, double up, double back, double spread) {}

    // limits
    static final int MAX, LIFE_TICKS, FADE_TICKS, CHECK_TICKS;
    static final double DRAW, NEAR, MID;
    /** Metres per millimetre of real case, enlargement included. */
    static final double MM;
    // motion
    static final double GRAVITY, AIR_DRAG, WATER_DRAG, WATER_GRAVITY, BOUNCE, BOUNCE_SLIDE, MIN_BOUNCE_SPEED, TUMBLE, ROLL_SLOW,
            SETTLE_SPEED;
    static final int MAX_BOUNCES;
    /** One belt link per this many rounds from belt-fed guns (0: none). */
    static final int LINK_EVERY;
    /** Share of the reload at which a revolver's cases drop out. */
    static final double CYLINDER_AT;

    private static final double BOLT_AT, PUMP_AT, STRAIGHT_PULL_AT;
    private static final Map<String, Kind> KINDS = new HashMap<>();
    private static final Map<String, Toss> TOSSES = new HashMap<>();
    private static final Map<String, float[]> PORTS = new HashMap<>();

    static {
        JsonObject root = read();
        JsonObject o = root.getAsJsonObject("limits");
        MAX = o.get("max").getAsInt();
        LIFE_TICKS = (int) Math.round(num(o, "seconds") * 20);
        FADE_TICKS = Math.max(1, (int) Math.round(num(o, "fadeSeconds") * 20));
        CHECK_TICKS = Math.max(1, (int) Math.round(num(o, "checkSeconds") * 20));
        DRAW = num(o, "drawDistance");
        NEAR = num(o, "nearDistance");
        MID = num(o, "midDistance");
        MM = num(root, "size") / 1000;

        o = root.getAsJsonObject("motion");
        GRAVITY = num(o, "gravity");
        AIR_DRAG = num(o, "airDrag");
        WATER_DRAG = num(o, "waterDrag");
        WATER_GRAVITY = num(o, "waterGravity");
        BOUNCE = num(o, "bounce");
        BOUNCE_SLIDE = num(o, "bounceSlide");
        MAX_BOUNCES = o.get("maxBounces").getAsInt();
        MIN_BOUNCE_SPEED = num(o, "minBounceSpeed");
        TUMBLE = Math.toRadians(num(o, "tumbleDegreesPerSecond"));
        ROLL_SLOW = num(o, "rollSlow");
        SETTLE_SPEED = num(o, "settleSpeed");

        o = root.getAsJsonObject("ejectAt");
        BOLT_AT = num(o, "bolt");
        PUMP_AT = num(o, "pump");
        STRAIGHT_PULL_AT = num(o, "straightPull");
        CYLINDER_AT = num(o, "cylinder");
        LINK_EVERY = root.get("linkEvery").getAsInt();

        for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("ejection").entrySet()) {
            JsonObject t = e.getValue().getAsJsonObject();
            TOSSES.put(e.getKey(), new Toss(num(t, "right"), num(t, "up"), num(t, "back"), num(t, "spread")));
        }
        for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("ports").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            PORTS.put(e.getKey(), new float[] {a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()});
        }
        for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("cases").entrySet()) {
            JsonObject c = e.getValue().getAsJsonObject();
            KINDS.put(e.getKey(), new Kind(e.getKey(), c.get("row").getAsInt(), num(c, "length"), num(c, "base"), num(c, "shoulder"),
                    num(c, "neck"), num(c, "shoulderAt"), num(c, "neckAt"), num(c, "rim"), c.get("sides").getAsInt()));
        }
    }

    /** The case left by a cartridge id, or null for ammunition that leaves none. */
    static Kind kind(String id) {
        return KINDS.get(id);
    }

    /** Ejection port of a model without a shell_eject locator (model units), or null. */
    static float[] port(String modelId) {
        return PORTS.get(modelId);
    }

    static Toss toss(GunItem gun, ItemStack stack) {
        Toss t = TOSSES.get(gun.gunId());
        if (t == null && gun.fireMode(stack).manualCycle()) t = TOSSES.get("manual");
        if (t == null) t = TOSSES.get(gun.spec().category().name());
        return t != null ? t : TOSSES.get("default");
    }

    /** Seconds from the shot until a hand-worked action throws the case out. */
    static double cycleDelay(FireMode mode, double cycleTime) {
        return cycleTime * switch (mode) {
            case PUMP -> PUMP_AT;
            case STRAIGHT_PULL -> STRAIGHT_PULL_AT;
            default -> BOLT_AT;
        };
    }

    private static double num(JsonObject o, String key) {
        return o.get(key).getAsDouble();
    }

    private static JsonObject read() {
        try (InputStream in = CasingData.class.getResourceAsStream(RESOURCE)) {
            if (in == null) throw new IllegalStateException("missing " + RESOURCE);
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + RESOURCE, e);
        }
    }

    private CasingData() {}
}
