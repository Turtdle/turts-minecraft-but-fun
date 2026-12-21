package com.modernarmory.server;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import com.modernarmory.Config;
import com.modernarmory.ModernArmory;
import com.modernarmory.attachment.GunStats;
import com.modernarmory.gun.AmmoInventory;
import com.modernarmory.gun.FireMode;
import com.modernarmory.gun.GunSpec;
import com.modernarmory.gun.ReloadContext;
import com.modernarmory.gun.ReloadTask;
import com.modernarmory.gun.ShotMath;
import com.modernarmory.gun.SoundSet;
import com.modernarmory.item.GunAnimations;
import com.modernarmory.item.GunItem;
import com.modernarmory.mastery.MasteryHandler;
import com.modernarmory.entity.BulletEntity;
import com.modernarmory.network.GunStatePayload;
import com.modernarmory.network.LocalSoundPayload;
import com.modernarmory.gun.InspectClip;
import com.modernarmory.network.InspectStep;
import com.modernarmory.network.ReloadStep;
import com.modernarmory.network.ShootPayload;
import com.modernarmory.network.ShotAckPayload;
import com.modernarmory.registry.ModSounds;
import com.modernarmory.registry.ModPlayerData;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import com.modernarmory.ballistics.Tracer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import com.geckolib.animatable.GeoItem;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Server-authoritative shots, ammo and reloads. The shooter's client decides when the trigger fires a round
 * (fire mode, cyclic rate: client.ShotPredictor, so the shot shows at once) and sends a {@link ShootPayload};
 * the server checks the gun may fire (in that slot, loaded, not reloading, not still being cocked after it was
 * pulled out, not faster than its cyclic rate)
 * and fires the real projectiles from the same random seed ({@link ShotMath}), so they fly where the
 * client's did. Damage is only ever done here. Clients also send "trigger held / aiming" state and reload /
 * fire-select requests.
 *
 * <p>Nothing here is gun-specific: reloading is the spec's {@link com.modernarmory.gun.Feed}, and
 * what leaves the muzzle is the cartridge's {@link com.modernarmory.gun.ProjectileLoad}.
 */
@EventBusSubscriber(modid = ModernArmory.MODID)
public final class GunHandler {
    public static final int ACTION_RELOAD = 0;
    public static final int ACTION_FIRE_MODE = 1;
    public static final int ACTION_INSPECT = 2;
    public static final int ACTION_STOP_INSPECT = 3;
    /**
     * Shots a client may fire ahead of the cyclic rate, to absorb network jitter (packets arrive bunched);
     * over any longer stretch it can't beat the rate.
     */
    private static final double MAX_CREDIT = 4;
    /** A client's aim may differ from the server's latest by this much (degrees) before the server's is used. */
    private static final float MAX_AIM_DIFF = 30f;
    /** The client's spread is used (so its tracer matches) unless tighter than this share of the server's own. */
    private static final double MIN_SPREAD_SHARE = 0.75;
    /**
     * A shot may arrive this many ticks before the server has finished cocking a gun that was just pulled out:
     * the shooter's client started cocking it when it switched, a little before the server heard of the switch.
     */
    private static final int DRAW_GRACE_TICKS = 2;

    private static final class State {
        boolean aiming;
        ReloadTask reload;
        /** Rounds that may be fired now (fire-rate limit), refilled at the gun's cyclic rate. */
        double credit = MAX_CREDIT;
        long creditNanos = System.nanoTime();
        /** The gun in hand last tick (hotbar slot and item): pulling out another one cocks it. */
        int heldSlot = -1;
        Item heldItem;
        /** Ticks until the gun just pulled out is cocked and may fire ({@link GunSpec#drawTicks()}). */
        int drawLeft;
        /** What the client was last told (GunStatePayload); null = nothing yet. */
        Boolean sentReloading, sentInfinite;

        boolean reloading() {
            return reload != null;
        }
    }

    private static final Map<UUID, State> STATES = new HashMap<>();

    private static State state(ServerPlayer player) {
        return STATES.computeIfAbsent(player.getUUID(), id -> new State());
    }

    public static void setInput(ServerPlayer player, boolean trigger, boolean aiming) {
        state(player).aiming = aiming;
        if (trigger || aiming) stopInspect(player);
    }

    private static void stopInspect(ServerPlayer player) {
        if (player.hasData(ModPlayerData.INSPECT)) player.removeData(ModPlayerData.INSPECT);
    }

    private static boolean infiniteAmmo(ServerPlayer player) {
        return player.isCreative() && Config.CREATIVE_INFINITE_AMMO.get();
    }

    /** Tells the shooter's client the reload / ammo state it predicts with, if it changed (or {@code force}). */
    private static void sendState(ServerPlayer player, State s, boolean force) {
        boolean reloading = s.reloading(), infinite = infiniteAmmo(player);
        if (!reloading && player.hasData(ModPlayerData.RELOAD_STEP)) player.removeData(ModPlayerData.RELOAD_STEP);
        if (!force && Boolean.valueOf(reloading).equals(s.sentReloading) && Boolean.valueOf(infinite).equals(s.sentInfinite)) return;
        s.sentReloading = reloading;
        s.sentInfinite = infinite;
        int slot = player.getInventory().getSelectedSlot();
        ItemStack stack = player.getInventory().getItem(slot);
        int ammo = stack.getItem() instanceof GunItem g ? g.ammo(stack) : 0;
        PacketDistributor.sendToPlayer(player, new GunStatePayload(reloading, reloading && s.reload.interruptible(), slot, ammo, infinite));
    }

    /** A round the shooter's client fired (and already shows): fire the real one, or refuse it. */
    public static void shoot(ServerPlayer player, ShootPayload p) {
        State s = state(player);
        int slot = player.getInventory().getSelectedSlot();
        ItemStack stack = player.getMainHandItem();
        boolean ok = p.slot() == slot && stack.getItem() instanceof GunItem && player.isAlive() && !player.isSpectator()
                && !ModPlayerData.jammed(player);
        GunItem gun = ok ? (GunItem) stack.getItem() : null;
        if (ok && s.drawLeft > DRAW_GRACE_TICKS) ok = false; // still cocking the gun just pulled out
        if (ok && s.reloading()) {
            if (s.reload.interruptible()) {
                s.reload = null; // tube magazine: stop loading and fire the chambered round
                sendState(player, s, false);
            } else ok = false;
        }
        if (ok) {
            long now = System.nanoTime();
            s.credit = Math.min(MAX_CREDIT, s.credit + (now - s.creditNanos) / 1e9 / gun.spec().cycleTime());
            s.creditNanos = now;
            ok = s.credit >= 1 - 1e-6;
        }
        boolean infinite = infiniteAmmo(player);
        if (ok && gun.ammo(stack) <= 0 && !infinite) ok = false;
        if (ok) {
            stopInspect(player);
            s.credit -= 1;
            fire(player, stack, gun, s, p);
            if (!infinite) gun.setAmmo(stack, gun.ammo(stack) - 1);
        }
        PacketDistributor.sendToPlayer(player, new ShotAckPayload(p.seq(), ok, slot,
                stack.getItem() instanceof GunItem g ? g.ammo(stack) : 0));
    }

    public static void action(ServerPlayer player, int action) {
        ItemStack stack = player.getMainHandItem();
        if (!(stack.getItem() instanceof GunItem gun)) return;
        State s = state(player);
        if (action != ACTION_INSPECT) stopInspect(player);
        switch (action) {
            case ACTION_INSPECT -> {
                if (!player.isAlive() || player.isSpectator() || s.aiming || s.reloading()
                        || s.drawLeft > DRAW_GRACE_TICKS || player.hasData(ModPlayerData.INSPECT)
                        || s.heldItem != gun || s.heldSlot != player.getInventory().getSelectedSlot() || !GunAnimations.hasId(stack)) return;
                player.setData(ModPlayerData.INSPECT, new InspectStep(player, GeoItem.getId(stack), s.heldSlot,
                        player.tickCount, InspectClip.of(gun.spec()).ticks()));
            }
            case ACTION_RELOAD -> startReload(player, gun, s);
            case ACTION_FIRE_MODE -> {
                if (s.reloading()) return;
                FireMode mode = gun.cycleFireMode(stack);
                player.sendOverlayMessage(Component.literal("Fire mode: " + mode.label()));
                gunSound(player, ModSounds.FIRE_SELECT.get(), 0.8f, 1.0f);
            }
            default -> {}
        }
    }

    @SubscribeEvent
    static void onPlayerTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer player) tick(player);
    }

    @SubscribeEvent
    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        STATES.remove(event.getEntity().getUUID());
    }

    /** A reload in progress, a held trigger, the cooldown: none of it survives respawning. */
    @SubscribeEvent
    static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        STATES.remove(event.getEntity().getUUID());
    }

    private static void tick(ServerPlayer player) {
        State s = state(player);
        ItemStack stack = player.getMainHandItem();
        var inspect = player.getExistingDataOrNull(ModPlayerData.INSPECT);
        if (inspect != null && (!inspect.active() || player.getInventory().getSelectedSlot() != inspect.slot()
                || stack.getItem() != s.heldItem || !GunAnimations.hasId(stack)
                || GeoItem.getId(stack) != inspect.instanceId())) stopInspect(player);
        if (!(stack.getItem() instanceof GunItem gun) || player.isSpectator() || !player.isAlive()) {
            s.reload = null;
            s.heldSlot = -1; // put away: the next gun pulled out is cocked again
            s.heldItem = null;
            s.drawLeft = 0;
        } else {
            // the GeckoLib instance id, so the shooter's client can play the fire animation itself (ShotPredictor)
            GeoItem.getOrAssignId(stack, player.level());
            int slot = player.getInventory().getSelectedSlot();
            if (slot != s.heldSlot || gun != s.heldItem) {
                s.heldSlot = slot;
                s.heldItem = gun;
                startDraw(player, gun, stack, s);
            } else if (s.drawLeft > 0) s.drawLeft--;
            if (s.reloading()) {
                // Replacing the weapon in the same slot also cancels the old feed task.
                var step = player.getExistingDataOrNull(ModPlayerData.RELOAD_STEP);
                if (step == null || slot != step.slot() || GeoItem.getId(stack) != step.instanceId()
                        || s.reload.tick()) s.reload = null;
            }
        }
        sendState(player, s, false);
    }

    /**
     * The real round for the client's shot {@code p}: rolled from the client's seed, so it follows the
     * client's prediction exactly (same spread, same pellets), aimed where the client aimed unless that
     * is implausibly far from where the server last saw the player look.
     */
    private static void fire(ServerPlayer player, ItemStack stack, GunItem gun, State s, ShootPayload p) {
        GunSpec spec = gun.spec();
        ServerLevel level = player.level();
        RandomSource rand = RandomSource.create(p.seed());
        GunStats stats = GunStats.of(gun, stack);

        boolean aimOk = Math.abs(Mth.wrapDegrees(p.yRot() - player.getYRot())) < MAX_AIM_DIFF
                && Math.abs(p.xRot() - player.getXRot()) < MAX_AIM_DIFF;
        float xRot = aimOk ? p.xRot() : player.getXRot(), yRot = aimOk ? p.yRot() : player.getYRot();
        double ours = ShotMath.spreadDeg(player, gun, stack, s.aiming);
        double spread = p.spread() >= ours * MIN_SPREAD_SHARE ? p.spread() : ours;
        ShotMath.Plan plan = ShotMath.plan(player, gun, stack, s.aiming, xRot, yRot, spread, rand);

        Tracer tracer = gun.loadedTracer(stack) ? spec.cartridge().tracer() : null;
        BulletEntity.shooterPredicts = true; // the shooter already drew these; only others are sent them
        try {
            spec.projectileLoad().launch(level, player, player.getEyePosition(), plan.dir(), spec,
                    spec.muzzleVelocity() * stats.velocity(), gun.gunId(), tracer, rand);
        } finally {
            BulletEntity.shooterPredicts = false;
        }
        MasteryHandler.onShot(player, gun, stack);

        // the shooter's client played its own report, smoke and fire animation; everyone else gets them here
        SoundSet sounds = spec.sounds();
        SoundEvent shot = (stats.suppressed() ? sounds.fireSuppressed() : sounds.fire()).get();
        level.playSound(player, player.getX(), player.getEyeY(), player.getZ(), shot, SoundSource.PLAYERS, 1.0f, plan.soundPitch());
        // manual action (bolt / pump) sound only in a manual mode (the SPAS-12 also fires semi-auto)
        if (sounds.cycle() != null && gun.fireMode(stack).manualCycle())
            level.playSound(player, player.getX(), player.getEyeY(), player.getZ(), sounds.cycle().get(), SoundSource.PLAYERS, 1.0f, 1.0f);
        Vec3 smoke = ShotMath.muzzleSmoke(player, s.aiming);
        for (ServerPlayer other : level.players())
            if (other != player) level.sendParticles(other, ParticleTypes.SMOKE, false, false, smoke.x, smoke.y, smoke.z, 1, 0.02, 0.02, 0.02, 0.01);
        GunAnimations.triggerForOthers(gun, player, stack, GunAnimations.FIRE);
    }

    /**
     * A gun was just pulled out: it is cocked ({@link GunSpec#drawTicks()}) before it can fire. Everyone else sees
     * and hears it here; the shooter's client plays its own at once (ShotPredictor).
     */
    private static void startDraw(ServerPlayer player, GunItem gun, ItemStack stack, State s) {
        s.drawLeft = gun.spec().drawTicks();
        if (s.drawLeft <= 0) return;
        SoundSet sounds = gun.spec().sounds();
        if (sounds.draw() != null)
            player.level().playSound(player, player.getX(), player.getEyeY(), player.getZ(), sounds.draw().get(), SoundSource.PLAYERS, 1.0f, 1.0f);
        GunAnimations.triggerForOthers(gun, player, stack, GunAnimations.DRAW);
    }

    private static void startReload(ServerPlayer player, GunItem gun, State s) {
        if (!s.reloading()) {
            ReloadTask task = gun.spec().feed().startReload(new Reloading(player, gun, player.getInventory().getSelectedSlot()));
            if (task != null) {
                s.reload = task;
                s.drawLeft = 0; // the reload chambers a round itself
            }
        }
        sendState(player, s, true); // the client holds its fire until it hears whether a reload started
    }

    /** The server side of a reload: the shooter's gun stack, inventory, sounds and animations. */
    private record Reloading(ServerPlayer player, GunItem gun, int slot) implements ReloadContext {
        private ItemStack stack() {
            return player.getInventory().getItem(slot);
        }

        private GunStats stats() {
            return GunStats.of(gun, stack());
        }

        @Override
        public int loaded() {
            return gun.ammo(stack());
        }

        @Override
        public void setLoaded(int rounds) {
            gun.setAmmo(stack(), rounds);
        }

        @Override
        public int magazineSize() {
            return stats().magazineSize();
        }

        @Override
        public int available() {
            return player.isCreative() ? Integer.MAX_VALUE : AmmoInventory.count(player.getInventory(), gun);
        }

        @Override
        public int take(int rounds) {
            // the first matching stack in the inventory (hotbar first) decides ball or tracer
            Item first = AmmoInventory.first(player.getInventory(), gun);
            if (first != null) gun.setLoadedTracer(stack(), first == gun.tracerAmmoItem());
            return player.isCreative() ? rounds : AmmoInventory.take(player.getInventory(), first, rounds);
        }

        @Override
        public int reloadTicks(boolean empty) {
            return Math.max(1, Math.round(stats().reloadTicks(empty) * MasteryHandler.effects(player, gun).reload()));
        }

        @Override
        public SoundSet sounds() {
            return gun.spec().sounds();
        }

        @Override
        public void cue(SoundEvent sound, String animation, boolean restart) {
            // longer reloads (bigger mags) play a touch slower
            gunSound(player, sound, 1.0f, 1.0f / Math.max(0.5f, stats().reload()));
            if (restart) GunAnimations.restart(gun, player, stack(), animation);
            else GunAnimations.trigger(gun, player, stack(), animation);
            boolean empty = GunAnimations.RELOAD_EMPTY.equals(animation);
            boolean first = !player.hasData(ModPlayerData.RELOAD_STEP);
            boolean last = gun.spec().feed() != com.modernarmory.gun.Feed.TUBE
                    || loaded() + 1 >= gun.spec().feed().capacity(magazineSize(), loaded()) || available() <= 1;
            player.setData(ModPlayerData.RELOAD_STEP, new ReloadStep(player, GeoItem.getId(stack()), slot,
                    player.tickCount, reloadTicks(empty), empty, first, last));
        }

        @Override
        public void noAmmo() {
            player.sendOverlayMessage(Component.literal("No " + gun.spec().cartridge().name() + " ammo"));
        }
    }

    /** Others hear it at the shooter's position; the shooter hears it attached to themself. */
    private static void gunSound(ServerPlayer player, SoundEvent sound, float volume, float pitch) {
        gunSound(player, sound, volume, pitch, 0f);
    }

    private static void gunSound(ServerPlayer player, SoundEvent sound, float volume, float pitch, float delay) {
        player.level().playSound(player, player.getX(), player.getEyeY(), player.getZ(), sound, SoundSource.PLAYERS, volume, pitch);
        PacketDistributor.sendToPlayer(player, new LocalSoundPayload(sound.location(), volume, pitch, delay));
    }

    private GunHandler() {}
}
