package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.at;
import static com.modernarmory.client.AutoTest.cmd;
import static com.modernarmory.client.AutoTest.look;
import static com.modernarmory.client.AutoTest.setHudHidden;
import static com.modernarmory.client.AutoTest.shot;

import java.util.List;
import java.util.UUID;

import com.modernarmory.ModernArmory;
import com.modernarmory.gun.FireMode;
import com.modernarmory.gun.GunDefinition;
import com.modernarmory.gun.Guns;
import com.modernarmory.registry.ModItems;
import com.modernarmory.server.GunHandler;
import com.mojang.authlib.GameProfile;

import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Spent cartridge cases ("casings" section).
 * <ul>
 *   <li>One case per shot, also at 1200 rpm (Vector, two rounds in some ticks) and for someone else's gun; one for a
 *       whole shot shell.</li>
 *   <li>Bolt and pump guns throw it when the action is worked, not at the shot.</li>
 *   <li>The Anaconda drops nothing when it fires, and exactly its spent cases during the reload.</li>
 *   <li>A smoke grenade drops nothing.</li>
 *   <li>A long M249 burst: everything comes to rest on the ground, nothing in it, no two cases in the same place; dig the ground
 *       away and they fall.</li>
 *   <li>They vanish after their lifetime, and there are never more than the limit.</li>
 * </ul>
 * Pictures: autotest_casings_pile (the M249's heap from the shooter's eyes), _pile_close, _third_person (being thrown out), _kinds
 * (every kind of case side by side).
 */
final class AutoTestCasings {
    private static final String[] GUNS = {"vector", "m2010", "m590", "anaconda", "m249"};
    private static final String[] KINDS = {"9x19", "45acp", "44mag", "50ae", "556x45", "762x39", "68x51", "762x51", "300wm",
            "338lm", "338nm", "50bmg", "12ga_00", "link"};
    /** Ground the player stands on. */
    private static final double GROUND = -60;
    private static final int BURST = 240;
    static final int LENGTH = 960;

    private static int cases, links, sent, checks, failures;
    private static RemotePlayer other;

    static void script(int t0) {
        at(t0, () -> {
            checks = failures = 0;
            cmd("gamemode creative"); cmd("clear @s"); cmd("time set noon"); cmd("tp @s 0.5 -60 0.5 180 0");
            cmd("fill -6 -61 -6 7 -61 6 minecraft:smooth_stone"); cmd("fill -6 -60 -8 7 -57 6 minecraft:air");
            for (String g : GUNS) cmd("give @s turtsarmory:" + g);
            cmd("give @s turtsarmory:grenade_m18");
        });
        at(t0 + 4, () -> { select(8); look(180, 0); Casings.clear(); });

        // 1) full auto at 1200 rpm
        at(t0 + 6, () -> select(0));
        at(t0 + 40, () -> { mark(); mc().options.keyAttack.setDown(true); });
        at(t0 + 52, () -> mc().options.keyAttack.setDown(false));
        at(t0 + 56, () -> check("Vector: one case per shot", shots() >= 8 && thrown() == shots(), thrown() + " cases, " + shots() + " shots"));

        // 2) bolt and pump: when the action opens
        manual(t0 + 60, 1, Guns.M2010);
        manual(t0 + 130, 2, Guns.M590);

        // 3) revolver: kept in the cylinder, dropped by the reload
        at(t0 + 200, () -> select(3));
        at(t0 + 232, () -> { mark(); mc().options.keyAttack.setDown(true); });
        at(t0 + 233, () -> mc().options.keyAttack.setDown(false));
        at(t0 + 250, () -> check("Anaconda: nothing dropped by the shot", shots() == 1 && thrown() == 0, thrown() + " cases, " + shots() + " shots"));
        at(t0 + 252, () -> server(p -> { // two rounds left of six
            var gun = ModItems.gun(Guns.ANACONDA);
            var stack = new ItemStack(gun);
            gun.setAmmo(stack, 2);
            p.setItemInHand(InteractionHand.MAIN_HAND, stack);
        }));
        at(t0 + 285, () -> { mark(); server(p -> GunHandler.action(p, GunHandler.ACTION_RELOAD)); });
        at(t0 + 291, () -> check("Anaconda: nothing before the ejector is pushed", thrown() == 0, thrown() + " cases"));
        int fired = Guns.ANACONDA.spec().magazineSize() - 2;
        at(t0 + 350, () -> check("Anaconda: its spent cases together, once", thrown() == fired, thrown() + " cases, " + fired + " spent"));

        // 4) no cases from a grenade
        at(t0 + 352, () -> { select(5); look(0, -10); mark(); }); // thrown away from the pictures
        at(t0 + 358, () -> mc().options.keyAttack.setDown(true));
        at(t0 + 370, () -> mc().options.keyAttack.setDown(false));
        at(t0 + 385, () -> check("smoke grenade: none", thrown() == 0, thrown() + " cases"));

        // 5) someone else's guns (their bullets as they arrive from the server)
        at(t0 + 387, () -> {
            other = new RemotePlayer(mc().level, new GameProfile(UUID.randomUUID(), "CasingTest"));
            other.setId(1_000_002); // 26.3 normally assigns this from the spawn packet
            other.setPos(3.5, GROUND, 0.5);
            other.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.gun(Guns.M4)));
            mc().level.addEntity(other);
            mark();
            Casings.onBullet(other);
            Casings.onBullet(mc().player); // ours are counted by the predictor
        });
        at(t0 + 389, () -> {
            check("another player's shot: one case, our own bullet: none here", thrown() == 1, thrown() + " cases");
            other.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.gun(Guns.M590)));
            mark();
            int pellets = Guns.M590.spec().cartridge().pellets();
            for (int i = 0; i < pellets; i++) Casings.onBullet(other);
        });
        at(t0 + 392, () -> check("another player's pump gun: not at the shot", thrown() == 0, thrown() + " cases"));
        at(t0 + 415, () -> {
            check("another player's shot shell: one hull for all its pellets", thrown() == 1, thrown() + " cases");
            other.discard();
        });

        // 6) the machine gun's heap
        at(t0 + 420, () -> { select(4); look(180, -4); Casings.clear(); });
        at(t0 + 455, () -> { mark(); mc().options.keyAttack.setDown(true); });
        at(t0 + 455 + BURST, () -> mc().options.keyAttack.setDown(false));
        int t = t0 + 455 + BURST; // t0 + 695
        at(t + 45, () -> { hud(true); lookAt(middle()); });
        at(t + 48, () -> {
            int l = Casings.links - links;
            check("M249: one case per shot, a link every " + CasingData.LINK_EVERY, shots() > 150 && thrown() == shots()
                    && Math.abs(l - shots() / (double) CasingData.LINK_EVERY) <= 1, thrown() + " cases, " + l + " links, " + shots() + " shots");
            checkHeap();
            shot("casings_pile");
        });
        at(t + 50, () -> { // eyes half a metre up
            Vec3 m = middle();
            cmd("gamemode spectator");
            cmd(String.format(java.util.Locale.ROOT, "tp @s %.2f -61.1 %.2f 180 40", m.x, m.z + 0.65));
        });
        at(t + 58, () -> lookAt(middle()));
        at(t + 60, () -> shot("casings_pile_close"));
        at(t + 62, () -> { // the ground under them goes
            cmd("fill -6 -61 -6 7 -61 6 minecraft:air");
        });
        at(t + 110, () -> {
            int up = 0;
            for (Casings.Casing c : Casings.list()) if (c.y > GROUND - 0.5) up++;
            check("ground dug away: they fall", up == 0 && Casings.count() > 0, up + " of " + Casings.count() + " still up there");
            cmd("fill -6 -62 -6 7 -61 6 minecraft:smooth_stone");
            cmd("gamemode creative"); cmd("tp @s 0.5 -60 0.5 180 0");
        });

        // 7) thrown out, seen from outside
        at(t + 118, () -> { Casings.clear(); look(180, 0); mc().options.setCameraType(CameraType.THIRD_PERSON_FRONT); });
        at(t + 135, () -> mc().options.keyAttack.setDown(true));
        at(t + 147, () -> shot("casings_third_person"));
        at(t + 149, () -> { mc().options.keyAttack.setDown(false); mc().options.setCameraType(CameraType.FIRST_PERSON); });

        // 8) every kind side by side
        at(t + 155, () -> {
            Casings.clear();
            select(8);
            for (int i = 0; i < KINDS.length; i++)
                for (int k = 0; k < 3; k++)
                    Casings.drop(mc().level, KINDS[i], new Vec3(0.5 + (i - (KINDS.length - 1) / 2.0) * 0.17, GROUND + 0.1 + k * 0.05, -0.55 + k * 0.12), 0.5 + k * 2.1);
        });
        at(t + 157, () -> { cmd("gamemode spectator"); cmd("tp @s 0.5 -61 0.5 180 34"); });
        at(t + 180, () -> lookAt(new Vec3(0.5, GROUND, -0.43)));
        at(t + 185, () -> shot("casings_kinds"));

        // 9) lifetime and limit
        at(t + 188, () -> {
            hud(false);
            cmd("gamemode creative"); cmd("tp @s 0.5 -60 0.5 180 0");
            Casings.clear();
            Casings.drop(mc().level, "556x45", new Vec3(0.5, GROUND + 0.5, -1.5), 0);
            Casings.age(CasingData.LIFE_TICKS - 30);
        });
        at(t + 208, () -> check("lies there for its lifetime", Casings.count() == 1, Casings.count() + " left"));
        at(t + 226, () -> {
            check("and is gone after it", Casings.count() == 0, Casings.count() + " left");
            for (int i = 0; i < CasingData.MAX + 60; i++)
                Casings.drop(mc().level, KINDS[i % KINDS.length], new Vec3(-1 + (i % 30) * 0.1, GROUND + 0.3 + i / 30 * 0.02, -3 + (i % 23) * 0.1), i);
            check("never more than the limit", Casings.count() == CasingData.MAX, Casings.count() + " of " + CasingData.MAX);
        });
        at(t + 262, () -> {
            check("room is made for the next ones", Casings.count() < CasingData.MAX && Casings.count() > CasingData.MAX / 2, Casings.count() + " left");
            Casings.clear();
            ModernArmory.LOGGER.info("[autotest] casings: {} of {} checks passed -> {}", checks - failures, checks, failures == 0 ? "PASS" : "FAIL");
        });
    }

    /** Fires one round of a bolt or pump gun: no case until its action is worked. */
    private static void manual(int t, int slot, GunDefinition gun) {
        FireMode mode = gun.spec().fireModes().getFirst();
        int opens = (int) (CasingData.cycleDelay(mode, gun.spec().cycleTime()) * 20);
        at(t, () -> select(slot));
        at(t + 34, () -> { mark(); mc().options.keyAttack.setDown(true); });
        at(t + 35, () -> mc().options.keyAttack.setDown(false));
        at(t + 34 + opens - 2, () -> check(gun.id() + ": no case at the shot", shots() == 1 && thrown() == 0, thrown() + " cases, " + shots() + " shots"));
        at(t + 34 + opens + 4, () -> check(gun.id() + ": one case as the action opens", thrown() == 1, thrown() + " cases"));
    }

    /** Everything lies still on the ground or on each other, none in it, no two in one place. */
    private static void checkHeap() {
        List<Casings.Casing> all = Casings.list();
        int sunk = 0, inside = 0;
        double top = 0;
        for (int i = 0; i < all.size(); i++) {
            Casings.Casing c = all.get(i);
            if (c.y - c.radius < c.floor - 1e-3 || Math.abs(c.floor - GROUND) > 1e-3) sunk++;
            top = Math.max(top, c.y - GROUND);
            for (int k = 0; k < i; k++) {
                Casings.Casing o = all.get(k);
                double dx = c.x - o.x, dy = c.y - o.y, dz = c.z - o.z, r = Math.min(c.radius, o.radius);
                if (dx * dx + dy * dy + dz * dz < r * r) inside++;
            }
        }
        check("the heap lies still", Casings.moving() == 0, Casings.moving() + " still moving");
        check("the heap lies on the ground, not in it", sunk == 0, sunk + " of " + all.size() + " off the floor's level");
        check("no two cases in the same place", inside <= all.size() / 50, inside + " pairs, heap " + Math.round(top * 100) + " cm high");
        check("within the limit", all.size() <= CasingData.MAX, all.size() + " of " + CasingData.MAX);
    }

    private static Vec3 middle() {
        double x = 0, z = 0;
        List<Casings.Casing> all = Casings.list();
        for (Casings.Casing c : all) {
            x += c.x;
            z += c.z;
        }
        return all.isEmpty() ? new Vec3(1.5, GROUND, 0) : new Vec3(x / all.size(), GROUND, z / all.size());
    }

    private static void lookAt(Vec3 p) {
        Vec3 d = p.subtract(Minecraft.getInstance().player.getEyePosition());
        look((float) Math.toDegrees(Math.atan2(-d.x, d.z)), (float) -Math.toDegrees(Math.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z))));
    }

    private static void mark() {
        cases = Casings.cases;
        links = Casings.links;
        sent = ShotPredictor.sent;
    }

    private static int thrown() {
        return Casings.cases - cases;
    }

    private static int shots() {
        return ShotPredictor.sent - sent;
    }

    private static void server(java.util.function.Consumer<net.minecraft.server.level.ServerPlayer> action) {
        var server = Minecraft.getInstance().getSingleplayerServer();
        server.execute(() -> action.accept(server.getPlayerList().getPlayers().getFirst()));
    }

    private static void select(int slot) {
        Minecraft.getInstance().player.getInventory().setSelectedSlot(slot);
    }

    private static void hud(boolean hidden) {
        setHudHidden(hidden);
    }

    private static void check(String label, boolean ok, String detail) {
        checks++;
        if (!ok) failures++;
        ModernArmory.LOGGER.info("[autotest] casings: {} ({}) -> {}", label, detail, ok ? "PASS" : "FAIL");
    }

    /** Read when a step runs: on 26.3 the script is written before the game exists. */
    private static Minecraft mc() { return Minecraft.getInstance(); }

    private AutoTestCasings() {}
}
