package com.modernarmory.client;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Random;

import org.joml.Vector3f;

import com.modernarmory.ModernArmory;
import com.modernarmory.attachment.GunStats;
import com.modernarmory.gun.Feed;
import com.modernarmory.gun.FireMode;
import com.modernarmory.item.GunItem;
import com.modernarmory.network.ReloadStep;
import com.modernarmory.registry.ModPlayerData;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;

/**
 * Spent cartridge cases, client side only (like {@link BulletHoles}: no entities, no packets, nothing saved). They leave
 * the gun's ejection port ({@link CasingPort}), tumble, bounce, roll and come to rest in heaps ({@link CasingPile}).
 * Every number is in casings.json ({@link CasingData}).
 *
 * <p>Who drops them, and when, from signals the client has anyway:
 * <ul>
 *   <li>your own shots: {@link ShotPredictor}, once per predicted round, at its moment within the tick;</li>
 *   <li>everyone else's (players, NPC gunmen): their bullet arriving ({@link #onBullet}); the server never sends you your own;</li>
 *   <li>bolt, pump and straight-pull guns: that shot, plus the time it takes to work the action;</li>
 *   <li>revolvers: nothing on the shot; all the spent ones together during the reload ({@link ReloadView}).</li>
 * </ul>
 *
 * <p>Cost: a case lying still is a few numbers in a list, looked at once a second (block under it, light, age). Only
 * moving ones (about a second each) look for blocks, one or two rays a tick. All are drawn in one batch with less detail
 * further away, and never more than {@link CasingData#MAX} exist; the oldest go first.
 */
public final class Casings {
    public static final ResourceLocation ATLAS = ModernArmory.id("textures/misc/casings.png");
    private static final double DT = 0.05;
    /** A case that has moved this long (ticks) stops where it is, or is given up when it is still in the air. */
    private static final int MAX_MOVING = 400;
    /** This many places below the limit the oldest start to fade, so none has to vanish at once. */
    private static final int HEADROOM = 40;
    private static final Random RAND = new Random();

    enum State { FLYING, ROLLING, RESTING }

    static final class Casing {
        final CasingData.Kind kind;
        final float[][] mesh;
        final double radius, half; // m
        final int id;
        /** Tick it is gone (it fades just before). */
        int dies;
        State state = State.FLYING;
        double x, y, z, vx, vy, vz; // middle of the case; m/s
        double yaw, pitch, roll, spinYaw, spinPitch; // radians, radians per tick
        double px, py, pz, pYaw, pPitch, pRoll; // a tick ago
        /** Moment within the coming tick it leaves the gun (0-1). */
        float from;
        int bounces, moved, movedTick = -1, light;
        double floor;
        BlockPos on;
        BlockState onState, inState;
        boolean gone;

        Casing(CasingData.Kind kind) {
            this.kind = kind;
            mesh = CasingMesh.of(kind);
            radius = kind.base() / 2 * CasingData.MM;
            half = kind.length() / 2 * CasingData.MM;
            id = made++;
            dies = now + CasingData.LIFE_TICKS;
        }
    }

    /** A case still in a hand-worked action. */
    private static final class Pending {
        final LivingEntity shooter;
        final GunItem gun;
        double seconds;

        Pending(LivingEntity shooter, GunItem gun, double seconds) {
            this.shooter = shooter;
            this.gun = gun;
            this.seconds = seconds;
        }
    }

    /** Pellets of a shot shell still to arrive: they all came out of one case. */
    private static final class Shell {
        final int tick;
        int left;

        Shell(int tick, int left) {
            this.tick = tick;
            this.left = left;
        }
    }

    /** Oldest first. */
    private static final ArrayDeque<Casing> ALL = new ArrayDeque<>();
    private static final List<Casing> MOVING = new ArrayList<>();
    private static final CasingPile PILE = new CasingPile();
    private static final List<Pending> PENDING = new ArrayList<>();
    private static final Map<Integer, Shell> SHELLS = new HashMap<>();
    /** Start tick of the last reload whose revolver has been emptied, by player. */
    private static final Map<Integer, Integer> EMPTIED = new HashMap<>();
    private static Level lastLevel;
    private static int now, made, belt;
    /** For tests: cases (without links) and links thrown so far. */
    static int cases, links;

    // ---- who drops them ---------------------------------------------------------------------------

    /** One of our own rounds, fired {@code offset} seconds into the coming tick (ShotPredictor). */
    static void onOwnShot(LivingEntity shooter, GunItem gun, ItemStack stack, float offset) {
        onShot(shooter, gun, stack, offset, (float) (offset / DT));
    }

    /** Someone else's bullet has just arrived from the server (entity.BulletEntity, through its ClientAccess). */
    public static void onBullet(Entity owner) {
        if (!(owner instanceof LivingEntity shooter) || owner == Minecraft.getInstance().player) return;
        ItemStack stack = shooter.getMainHandItem();
        if (!(stack.getItem() instanceof GunItem gun)) return;
        enter(shooter.level());
        int pellets = gun.spec().cartridge().pellets();
        if (pellets > 1) {
            Shell shell = SHELLS.get(owner.getId());
            if (shell != null && shell.left > 0 && now - shell.tick <= 2) {
                shell.left--;
                return;
            }
            SHELLS.put(owner.getId(), new Shell(now, pellets - 1));
        }
        onShot(shooter, gun, stack, 0, 1);
    }

    private static void onShot(LivingEntity shooter, GunItem gun, ItemStack stack, float offset, float partial) {
        if (gun.spec().feed() == Feed.CYLINDER) return; // a revolver keeps them until it is reloaded
        FireMode mode = gun.fireMode(stack);
        if (mode.manualCycle()) {
            enter(shooter.level());
            PENDING.add(new Pending(shooter, gun, offset + CasingData.cycleDelay(mode, gun.spec().cycleTime())));
        } else {
            eject(shooter, gun, stack, (float) (offset / DT), partial, 1);
        }
    }

    /** @param from    moment within the coming tick
     *  @param partial moment within the shooter's current movement step */
    private static void eject(LivingEntity shooter, GunItem gun, ItemStack stack, float from, float partial, int count) {
        CasingData.Kind kind = CasingData.kind(gun.spec().cartridge().id());
        if (kind == null) return;
        Level level = shooter.level();
        enter(level);
        double seen = CasingData.DRAW + 8;
        if (shooter.position().distanceToSqr(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition()) > seen * seen) return;
        CasingPort.Port port = CasingPort.of(shooter, gun, stack, partial);
        Vec3 at = port.at(), eye = shooter.getEyePosition(partial);
        BlockHitResult wall = clip(level, eye, at); // against a wall the port may be inside it
        if (wall != null) at = wall.getLocation().lerp(eye, Math.min(1, 0.06 / Math.max(0.06, wall.getLocation().distanceTo(eye))));
        Vec3 carry = new Vec3(shooter.getX() - shooter.xo, shooter.getY() - shooter.yo, shooter.getZ() - shooter.zo).scale(1 / DT);
        if (carry.lengthSqr() > 60 * 60) carry = Vec3.ZERO; // moved by a teleport, not by running
        CasingData.Toss toss = CasingData.toss(gun, stack);
        for (int i = 0; i < count; i++) {
            toss(kind, port, at, carry, toss, from);
            cases++;
        }
        if (gun.spec().feed() == Feed.BELT && CasingData.LINK_EVERY > 0 && belt++ % CasingData.LINK_EVERY == 0) {
            toss(CasingData.kind("link"), port, at, carry, toss, from);
            links++;
        }
    }

    private static void toss(CasingData.Kind kind, CasingPort.Port port, Vec3 at, Vec3 carry, CasingData.Toss t, float from) {
        Vec3 v = carry.add(port.right().scale(t.right() + RAND.nextGaussian() * t.spread()))
                .add(port.up().scale(t.up() + RAND.nextGaussian() * t.spread()))
                .add(port.back().scale(t.back() + RAND.nextGaussian() * t.spread()));
        Casing c = new Casing(kind);
        c.x = c.px = at.x;
        c.y = c.py = at.y;
        c.z = c.pz = at.z;
        c.vx = v.x;
        c.vy = v.y;
        c.vz = v.z;
        c.from = from;
        // it leaves lying along the barrel, mouth forward, and starts to tumble
        c.yaw = c.pYaw = Math.atan2(-port.back().z, -port.back().x);
        c.pitch = c.pPitch = Math.asin(Math.max(-1, Math.min(1, -port.back().y)));
        c.roll = c.pRoll = RAND.nextDouble() * Math.PI * 2;
        double turn = CasingData.TUMBLE * DT;
        c.spinYaw = (RAND.nextDouble() - 0.5) * turn;
        c.spinPitch = (RAND.nextBoolean() ? 1 : -1) * (0.6 + 0.6 * RAND.nextDouble()) * turn;
        c.light = light(lastLevel, c);
        while (ALL.size() >= CasingData.MAX) release(ALL.pollFirst(), true);
        ALL.addLast(c);
        MOVING.add(c);
    }

    /** Hand-worked actions that open during the coming tick. */
    private static void tickPending() {
        for (Iterator<Pending> it = PENDING.iterator(); it.hasNext(); ) {
            Pending p = it.next();
            ItemStack held = p.shooter.getMainHandItem();
            if (p.shooter.isRemoved() || !p.shooter.isAlive() || held.getItem() != p.gun) {
                it.remove(); // put away (or dropped) before the action was worked
            } else if (p.seconds < DT) {
                float from = (float) Math.max(0, p.seconds / DT);
                it.remove();
                eject(p.shooter, p.gun, held, from, from, 1);
            } else {
                p.seconds -= DT;
            }
        }
    }

    /** Revolvers whose ejector rod has just been pushed: every fired case at once. */
    private static void tickRevolvers(Level level) {
        for (Player player : level.players()) {
            ItemStack stack = player.getMainHandItem();
            if (!(stack.getItem() instanceof GunItem gun) || gun.spec().feed() != Feed.CYLINDER) continue;
            float t = ReloadView.progress(player.getId(), stack, 0);
            if (t < CasingData.CYLINDER_AT) continue; // not reloading (-1), or not that far yet
            ReloadStep step = player.getExistingDataOrNull(ModPlayerData.RELOAD_STEP);
            if (step == null) continue;
            Integer done = EMPTIED.put(player.getId(), step.startTick());
            if (done != null && done == step.startTick()) continue;
            if (t > CasingData.CYLINDER_AT + 0.2) continue; // came into view with the cylinder already empty
            int spent = GunStats.of(gun, stack).magazineSize() - gun.ammo(stack); // the rounds are counted in at the end
            if (spent > 0) eject(player, gun, stack, 0, 0, spent);
        }
    }

    // ---- flight and rest --------------------------------------------------------------------------

    /** Another world (or none): forget everything. */
    private static void enter(Level level) {
        if (level == lastLevel) return;
        clear();
        lastLevel = level;
    }

    /** Registered after ClientState.onClientTick, so a case fired this tick already moves this tick. */
    static void tick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        enter(mc.level);
        if (mc.level == null || mc.isPaused()) return;
        Level level = mc.level;
        now++;
        tickPending();
        tickRevolvers(level);

        for (int i = 0; i < MOVING.size(); i++) {
            Casing c = MOVING.get(i);
            if (c.gone) continue;
            c.px = c.x;
            c.py = c.y;
            c.pz = c.z;
            c.pYaw = c.yaw;
            c.pPitch = c.pitch;
            c.pRoll = c.roll;
            if (c.moved++ > 0) c.from = 0;
            c.movedTick = now;
            if (c.moved > MAX_MOVING && c.state == State.FLYING) c.gone = true;
            else if (c.state == State.FLYING) fly(level, c, 1 - c.from);
            else roll(level, c);
            c.light = light(level, c);
        }
        MOVING.removeIf(c -> c.gone || c.state == State.RESTING);

        int excess = ALL.size() - (CasingData.MAX - HEADROOM);
        for (Casing c : ALL) {
            if (excess-- > 0) c.dies = Math.min(c.dies, now + CasingData.FADE_TICKS);
            if (c.state == State.RESTING && (c.id + now) % CasingData.CHECK_TICKS == 0) c.gone |= !undisturbed(level, c);
        }
        // a case leaving the list lets go of the ones lying on it
        while (!ALL.isEmpty() && (ALL.peekFirst().dies <= now || ALL.peekFirst().gone)) release(ALL.pollFirst(), true);
        ALL.removeIf(c -> c.gone);
    }

    /** The rare look at a resting case. False: its place is gone (unloaded). Something changed under or around it: it falls again. */
    private static boolean undisturbed(Level level, Casing c) {
        BlockPos in = BlockPos.containing(c.x, c.y, c.z);
        if (!level.isLoaded(in)) {
            PILE.remove(c);
            return false;
        }
        if (level.getBlockState(in) != c.inState || level.getBlockState(c.on) != c.onState) release(c, false);
        c.light = light(level, c);
        return true;
    }

    private static void fly(Level level, Casing c, double part) {
        BlockPos in = BlockPos.containing(c.x, c.y, c.z);
        FluidState fluid = level.getFluidState(in);
        boolean wet = !fluid.isEmpty() && c.y < in.getY() + fluid.getHeight(level, in);
        if (wet && fluid.is(FluidTags.LAVA)) {
            c.gone = true;
            return;
        }
        double dt = DT * part, drag = wet ? CasingData.WATER_DRAG : CasingData.AIR_DRAG, turn = wet ? part * 0.3 : part;
        c.vy -= CasingData.GRAVITY * (wet ? CasingData.WATER_GRAVITY : 1) * dt;
        c.vx *= drag;
        c.vy *= drag;
        c.vz *= drag;
        c.yaw += c.spinYaw * turn;
        c.pitch += c.spinPitch * turn;
        double nx = c.x + c.vx * dt, ny = c.y + c.vy * dt, nz = c.z + c.vz * dt, floor = Double.NaN;
        boolean falling = c.vy <= 0;
        BlockHitResult hit = clip(level, new Vec3(c.x, c.y, c.z), new Vec3(nx, falling ? ny - c.radius : ny + c.radius, nz));
        if (hit != null) {
            if (hit.isInside()) { // a block was put on top of it
                c.gone = true;
                return;
            }
            Vec3 at = hit.getLocation();
            Direction face = hit.getDirection();
            nx = at.x + face.getStepX() * c.radius;
            nz = at.z + face.getStepZ() * c.radius;
            if (face == Direction.UP) {
                floor = at.y;
                c.on = hit.getBlockPos();
            } else if (face == Direction.DOWN) {
                ny = at.y - c.radius - 1e-3;
                c.vy *= -CasingData.BOUNCE;
            } else { // off a wall
                ny = falling ? Math.max(ny, at.y) : Math.min(ny, at.y);
                if (face.getAxis() == Direction.Axis.X) c.vx *= -CasingData.BOUNCE;
                else c.vz *= -CasingData.BOUNCE;
            }
        }
        double top = Double.NaN;
        if (falling && (hit == null || hit.getDirection() == Direction.UP)) {
            List<Casing> near = PILE.near(nx, nz);
            BlockHitResult below = floor == floor || near.isEmpty() ? null : below(level, nx, Math.max(c.y, ny), nz);
            if (below != null && !below.isInside()) { // no floor within reach yet, but other cases may be
                double t = PILE.seat(c, near, nx, nz, below.getLocation().y, Math.max(c.y, ny) + 0.12);
                if (ny <= t) {
                    floor = below.getLocation().y;
                    c.on = below.getBlockPos();
                    top = t;
                }
            } else if (floor == floor) {
                top = PILE.seat(c, near, nx, nz, floor, Math.max(c.y, ny) + 0.12);
            }
        }
        c.x = nx;
        c.z = nz;
        if (top != top) { // still in the air
            c.y = ny;
            return;
        }
        c.y = top;
        c.floor = floor;
        if (c.bounces < CasingData.MAX_BOUNCES && -c.vy > CasingData.MIN_BOUNCE_SPEED) {
            c.bounces++;
            c.vy *= -CasingData.BOUNCE * (0.75 + 0.5 * RAND.nextDouble());
            double a = RAND.nextGaussian() * 0.5, cos = Math.cos(a) * CasingData.BOUNCE_SLIDE, sin = Math.sin(a) * CasingData.BOUNCE_SLIDE;
            double vx = c.vx * cos - c.vz * sin;
            c.vz = c.vx * sin + c.vz * cos;
            c.vx = vx;
            c.spinPitch *= 0.4 + 0.4 * RAND.nextDouble();
            c.spinYaw += RAND.nextGaussian() * 0.25;
        } else {
            c.state = State.ROLLING;
            c.vy = 0;
            untumble(c);
        }
    }

    /** Rewrites a tumbled attitude as the same one with its tilt within a quarter turn, so it can ease flat. */
    private static void untumble(Casing c) {
        double whole = Math.rint(c.pitch / (2 * Math.PI)) * 2 * Math.PI;
        c.pitch -= whole;
        c.pPitch -= whole;
        if (Math.abs(c.pitch) <= Math.PI / 2) return;
        double half = Math.copySign(Math.PI, c.pitch);
        c.pitch = half - c.pitch;
        c.pPitch = half - c.pPitch;
        c.yaw += Math.PI;
        c.pYaw += Math.PI;
        c.roll += Math.PI;
        c.pRoll += Math.PI;
    }

    private static void roll(Level level, Casing c) {
        double nx = c.x + c.vx * DT, nz = c.z + c.vz * DT, speed = Math.sqrt(c.vx * c.vx + c.vz * c.vz);
        if (speed > 1e-3) {
            double ahead = c.radius / speed;
            BlockHitResult wall = clip(level, new Vec3(c.x, c.y, c.z), new Vec3(nx + c.vx * ahead, c.y, nz + c.vz * ahead));
            if (wall != null) {
                if (wall.getDirection().getAxis() == Direction.Axis.X) c.vx *= -CasingData.BOUNCE;
                else c.vz *= -CasingData.BOUNCE;
                nx = c.x;
                nz = c.z;
            }
        }
        BlockHitResult below = below(level, nx, c.y, nz);
        if (below != null && below.isInside()) {
            c.gone = true;
            return;
        }
        double floor = below == null ? c.y - 1 : below.getLocation().y;
        List<Casing> near = PILE.near(nx, nz);
        double top = PILE.seat(c, near, nx, nz, floor, c.y + 0.12), tilt = PILE.pitch;
        if (top < c.y - 2 * c.radius - 0.01) { // over an edge
            c.state = State.FLYING;
            c.x = nx;
            c.z = nz;
            c.bounces = Math.min(c.bounces, CasingData.MAX_BOUNCES - 1);
            c.spinPitch = (RAND.nextDouble() - 0.5) * CasingData.TUMBLE * DT;
            return;
        }
        if (top > c.y + c.radius || speed < CasingData.SETTLE_SPEED || c.moved > MAX_MOVING) {
            settle(level, c); // against another case, or out of speed
            return;
        }
        if (below != null) c.on = below.getBlockPos();
        c.floor = floor;
        c.x = nx;
        c.z = nz;
        c.y += (top - c.y) * 0.6;
        c.pitch += (tilt - c.pitch) * 0.5;
        c.yaw += c.spinYaw * 0.5;
        c.spinYaw *= 0.7;
        c.roll += (c.vx * Math.sin(c.yaw) - c.vz * Math.cos(c.yaw)) * DT / c.radius;
        c.vx *= CasingData.ROLL_SLOW;
        c.vz *= CasingData.ROLL_SLOW;
    }

    /** Comes to rest, first sliding down off a heap too steep to lie on. */
    private static void settle(Level level, Casing c) {
        double top = PILE.seat(c, PILE.near(c.x, c.z), c.x, c.z, c.floor, c.y + 0.12), tilt = PILE.pitch, step = c.radius;
        for (int k = 0; k < 8; k++) {
            double best = top - step * 0.45, bestTilt = 0, bx = 0, bz = 0;
            boolean found = false;
            List<Casing> near = PILE.near(c.x, c.z);
            for (int i = 0; i < 8 && !near.isEmpty(); i++) {
                double a = i * Math.PI / 4, x = c.x + Math.cos(a) * step, z = c.z + Math.sin(a) * step;
                double y = PILE.seat(c, near, x, z, c.floor, c.y + 0.12);
                if (y < best) {
                    best = y;
                    bestTilt = PILE.pitch;
                    bx = x;
                    bz = z;
                    found = true;
                }
            }
            if (!found) break;
            BlockHitResult below = below(level, bx, top, bz);
            if (below == null || below.isInside() || Math.abs(below.getLocation().y - c.floor) > 0.01) break; // the floor ends here
            c.on = below.getBlockPos();
            c.x = bx;
            c.z = bz;
            top = best;
            tilt = bestTilt;
        }
        c.y = top;
        c.pitch = tilt;
        c.vx = c.vy = c.vz = 0;
        c.state = State.RESTING;
        c.inState = level.getBlockState(BlockPos.containing(c.x, c.y, c.z));
        c.onState = level.getBlockState(c.on);
        PILE.add(c);
    }

    /** Takes a case out of the heap, for good or to fall again, and with it whichever ones no longer lie on anything. */
    private static void release(Casing first, boolean forGood) {
        ArrayDeque<Casing> loose = new ArrayDeque<>();
        if (forGood) {
            first.gone = true;
            if (first.state != State.RESTING) return;
            PILE.remove(first);
            loosen(first, loose);
        } else {
            loose.add(first);
        }
        for (Casing c = loose.poll(); c != null; c = loose.poll()) {
            if (c.state != State.RESTING) continue;
            PILE.remove(c);
            c.state = State.FLYING;
            c.bounces = CasingData.MAX_BOUNCES;
            c.moved = 0;
            c.from = 0;
            c.spinYaw = c.spinPitch = 0;
            MOVING.add(c);
            loosen(c, loose);
        }
    }

    private static void loosen(Casing gone, ArrayDeque<Casing> loose) {
        for (Casing o : PILE.near(gone.x, gone.z)) {
            if (o.y > gone.y + 0.002 && PILE.seat(o, PILE.near(o.x, o.z), o.x, o.z, o.floor, o.y - 1e-4) < o.y - 0.004) loose.add(o);
        }
    }

    private static BlockHitResult below(Level level, double x, double y, double z) {
        return clip(level, new Vec3(x, y + 0.01, z), new Vec3(x, y - 1, z));
    }

    private static BlockHitResult clip(Level level, Vec3 a, Vec3 b) {
        BlockHitResult hit = level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
        return hit.getType() == HitResult.Type.MISS ? null : hit;
    }

    private static int light(Level level, Casing c) {
        return LevelRenderer.getLightColor(level, BlockPos.containing(c.x, c.y + 0.05, c.z));
    }

    // ---- drawing ----------------------------------------------------------------------------------

    /**
     * One batch, with camera-relative coordinates (see BulletHoles.render), before the water and the particles: cases are solid.
     */
    static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_BLOCK_ENTITIES || ALL.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.level != lastLevel) return;
        Vec3 cam = event.getCamera().getPosition();
        Vector3f look = event.getCamera().getLookVector();
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        RenderType type = RenderType.entityCutout(ATLAS);
        draw(buffers.getBuffer(type), new PoseStack().last(), cam, new Vector3f(look), partial);
        buffers.endBatch(type);
    }

    private static void draw(VertexConsumer vc, PoseStack.Pose pose, Vec3 cam, Vector3f look, float partial) {
        double near = CasingData.NEAR * CasingData.NEAR, mid = CasingData.MID * CasingData.MID, far = CasingData.DRAW * CasingData.DRAW;
        double tooClose = ClientState.scopedIn() ? 1.5 * 1.5 : 0; // through a scope, your own cases would fly past the lens
        Vector3f at = new Vector3f(), along = new Vector3f(), up = new Vector3f(), side = new Vector3f();
        for (Casing c : ALL) {
            double x = c.x, y = c.y, z = c.z, yaw = c.yaw, pitch = c.pitch, roll = c.roll;
            if (c.movedTick == now) { // it moved this tick: between then and now
                double t = (partial - c.from) / (1 - c.from);
                if (t < 0) continue; // not out of the gun yet
                x = c.px + (x - c.px) * t;
                y = c.py + (y - c.py) * t;
                z = c.pz + (z - c.pz) * t;
                yaw = c.pYaw + (yaw - c.pYaw) * t;
                pitch = c.pPitch + (pitch - c.pPitch) * t;
                roll = c.pRoll + (roll - c.pRoll) * t;
            }
            x -= cam.x;
            y -= cam.y;
            z -= cam.z;
            double d2 = x * x + y * y + z * z;
            if (d2 > far || d2 < tooClose || x * look.x() + y * look.y() + z * look.z() < -0.2) continue; // too far, or behind you
            float size = Math.min(1, (c.dies - now - partial) / CasingData.FADE_TICKS); // the oldest shrink into the floor
            if (size <= 0) continue;
            y -= c.radius * (1 - size);

            float cy = (float) Math.cos(yaw), sy = (float) Math.sin(yaw), cp = (float) Math.cos(pitch), sp = (float) Math.sin(pitch);
            float cr = (float) Math.cos(roll), sr = (float) Math.sin(roll);
            float ux = -cy * sp, uz = -sy * sp; // straight up from the case before it is rolled: (ux, cp, uz); sideways: (-sy, 0, cy)
            pose.pose().transformPosition(at.set((float) x, (float) y, (float) z));
            pose.pose().transformDirection(along.set(cp * cy, sp, cp * sy));
            pose.pose().transformDirection(up.set(ux * cr - sy * sr, cp * cr, uz * cr + cy * sr));
            pose.pose().transformDirection(side.set(-sy * cr - ux * sr, -cp * sr, cy * cr - uz * sr));
            float[] v = c.mesh[d2 < near ? CasingMesh.NEAR : d2 < mid ? CasingMesh.MID : CasingMesh.FAR];
            for (int i = 0; i < v.length; i += CasingMesh.STRIDE) {
                float a = v[i] * size, b = v[i + 1] * size, s = v[i + 2] * size, na = v[i + 5], nb = v[i + 6], ns = v[i + 7];
                vc.addVertex(at.x + along.x * a + up.x * b + side.x * s,
                        at.y + along.y * a + up.y * b + side.y * s,
                        at.z + along.z * a + up.z * b + side.z * s,
                        -1, v[i + 3], v[i + 4], OverlayTexture.NO_OVERLAY, c.light,
                        along.x * na + up.x * nb + side.x * ns,
                        along.y * na + up.y * nb + side.y * ns,
                        along.z * na + up.z * nb + side.z * ns);
            }
        }
    }

    // ---- for the autotest -------------------------------------------------------------------------

    static void clear() {
        ALL.clear();
        MOVING.clear();
        PILE.clear();
        PENDING.clear();
        SHELLS.clear();
        EMPTIED.clear();
    }

    static int count() {
        return ALL.size();
    }

    static int moving() {
        return MOVING.size();
    }

    static List<Casing> list() {
        return new ArrayList<>(ALL);
    }

    /** Lets a case of this kind fall from a point. */
    static void drop(Level level, String kind, Vec3 at, double yaw) {
        enter(level);
        CasingPort.Port port = new CasingPort.Port(at, new Vec3(-Math.sin(yaw), 0, Math.cos(yaw)), new Vec3(0, 1, 0),
                new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw)));
        toss(CasingData.kind(kind), port, at, Vec3.ZERO, new CasingData.Toss(0, 0, 0, 0.05), 0);
    }

    /** Makes every case this much older. */
    static void age(int ticks) {
        for (Casing c : ALL) c.dies -= ticks;
    }

    private Casings() {}
}
