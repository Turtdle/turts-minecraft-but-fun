package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.at;
import static com.modernarmory.client.AutoTest.cmd;
import static com.modernarmory.client.AutoTest.look;
import static com.modernarmory.client.AutoTest.shot;

import com.modernarmory.ModernArmory;
import com.modernarmory.gun.GunDefinition;
import com.modernarmory.gun.Guns;
import com.modernarmory.item.GunAnimations;

import net.minecraft.client.Minecraft;
import software.bernie.geckolib.cache.GeckoLibCache;

/**
 * Guns are cocked as they are pulled out ("draw" section).
 * <ul>
 *   <li>Every catalog gun's "draw" animation is as long as its spec's draw time (tools/modelgen sets the animation by
 *       how the gun is cocked, the Java spec by family; they must agree), a gun with no draw time has none, and its
 *       draw sound is in sounds.json.</li>
 *   <li>A Glock, M4, M2010, M590 and AK-47 are pulled out one after another; screenshots autotest_draw_&lt;gun&gt;_grab
 *       (hand on the action), _back (action at the rear) and _home (just closed).</li>
 *   <li>The AK-47 (full auto) is pulled out with the trigger already held: no round may leave before it is cocked,
 *       rounds must follow right after, and the server must accept every one.</li>
 * </ul>
 */
final class AutoTestDraw {
    /** Guns filmed, their hotbar slots in order, and the ticks after the switch to film "grab" and "back". */
    private static final String[] GUNS = {"glock17", "m4", "m2010", "m590", "ak47"};
    private static final int[][] FRAMES = {{10, 12, 15}, {11, 13, 16}, {10, 15, 23}, {7, 10, 15}, {10, 13, 17}};
    private static final int PER_GUN = 32;
    static final int LENGTH = 8 + PER_GUN * GUNS.length + 30;

    private static int sentBefore, refusedBefore, sentWhileCocking, drawTicks;

    static void script(int t0) {
        Minecraft mc = Minecraft.getInstance();
        at(t0, () -> {
            cmd("gamemode creative"); cmd("clear @s"); cmd("time set noon"); cmd("tp @s 0.5 -60 0.5 180 0");
            for (String g : GUNS) cmd("give @s turtsarmory:" + g);
        });
        at(t0 + 3, () -> { mc.player.getInventory().selected = 8; look(180, 0); }); // empty hands
        at(t0 + 5, AutoTestDraw::checkCatalog);
        for (int i = 0; i < GUNS.length; i++) {
            int t = t0 + 8 + PER_GUN * i, slot = i;
            String gun = GUNS[i];
            boolean fireTest = gun.equals("ak47");
            at(t, () -> {
                if (fireTest) {
                    sentBefore = ShotPredictor.sent;
                    refusedBefore = ShotPredictor.refused;
                    mc.options.keyAttack.setDown(true); // trigger held as it comes out
                }
                mc.player.getInventory().selected = slot;
            });
            at(t + FRAMES[i][0], () -> shot("draw_" + gun + "_grab"));
            at(t + FRAMES[i][1], () -> shot("draw_" + gun + "_back"));
            at(t + FRAMES[i][2], () -> shot("draw_" + gun + "_home"));
            if (fireTest) {
                at(t + 2, () -> drawTicks = ShotPredictor.drawLeft());
                at(t + 18, () -> sentWhileCocking = ShotPredictor.sent - sentBefore); // drawTicks 20: still cocking
                at(t + 30, () -> mc.options.keyAttack.setDown(false));
                at(t + 44, () -> {
                    int sent = ShotPredictor.sent - sentBefore, refused = ShotPredictor.refused - refusedBefore;
                    boolean ok = drawTicks > 10 && sentWhileCocking == 0 && sent > 0 && refused == 0;
                    ModernArmory.LOGGER.info("[autotest] draw fire: AK-47 pulled out with the trigger held, cocking {} ticks: "
                            + "{} rounds while cocking, {} after, {} refused by the server -> {}", drawTicks + 2,
                            sentWhileCocking, sent, refused, ok ? "PASS" : "FAIL");
                });
            }
        }
    }

    /** Every gun: draw animation length = spec draw time (GeckoLib 4 bakes lengths in ticks), draw sound defined. */
    private static void checkCatalog() {
        Minecraft mc = Minecraft.getInstance();
        int bad = 0, racked = 0;
        for (GunDefinition def : Guns.all()) {
            var baked = GeckoLibCache.getBakedAnimations().get(ModernArmory.id("animations/item/" + def.modelId() + ".animation.json"));
            var anim = baked == null ? null : baked.getAnimation(GunAnimations.DRAW);
            int want = def.spec().drawTicks();
            double have = anim == null ? 0 : anim.length();
            var sound = def.spec().sounds().draw();
            boolean soundOk = want == 0 || (sound != null && mc.getSoundManager().getSoundEvent(sound.get().getLocation()) != null);
            if (Math.abs(have - want) > 1 || !soundOk) {
                ModernArmory.LOGGER.warn("[autotest] draw MISMATCH {}: spec {} ticks, animation {} ticks, sound {}", def.id(), want,
                        have, sound == null ? "none" : sound.get().getLocation() + (soundOk ? "" : " MISSING"));
                bad++;
            }
            if (want > 0) racked++;
        }
        ModernArmory.LOGGER.info("[autotest] draw catalog: {} guns, {} cocked when pulled out, {} -> {}", Guns.all().size(), racked,
                bad == 0 ? "animation lengths + sounds match" : bad + " mismatch(es)", bad == 0 ? "PASS" : "FAIL");
    }

    private AutoTestDraw() {}
}
