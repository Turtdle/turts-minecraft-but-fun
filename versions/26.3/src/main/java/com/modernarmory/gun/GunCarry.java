package com.modernarmory.gun;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

import com.modernarmory.ModernArmory;
import com.modernarmory.armor.KevlarWearable;
import com.modernarmory.item.GunItem;

import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.ItemEntityPickupEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** Survival hotbar limit. Extra guns move into ordinary inventory storage. */
@EventBusSubscriber(modid = ModernArmory.MODID)
public final class GunCarry {
    /** Guns anyone can carry. */
    public static final int BASE_GUNS = 2;
    /** Walking speed lost carrying two or more main arms in a heavy vest. */
    public static final double LOADED_SLOWDOWN = 0.25;
    private static final int HOTBAR_SIZE = 9;
    private static final int STORAGE_END = 36;
    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
    private static final net.minecraft.resources.Identifier LOAD_ID = ModernArmory.id("gun_load");
    private static final AttributeModifier LOAD = new AttributeModifier(LOAD_ID, -LOADED_SLOWDOWN, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    /** Last tick each player was told about the limit (so the message doesn't spam). */
    private static final Map<Player, Long> TOLD = new WeakHashMap<>();

    /** Guns {@code p} may carry. */
    public static int limit(Player p) {
        return BASE_GUNS;
    }

    public static boolean heavyVest(Player p) {
        for (EquipmentSlot slot : ARMOR)
            if (p.getItemBySlot(slot).getItem() instanceof KevlarWearable k && k.piece().extraGuns() > 0) return true;
        return false;
    }

    /** Inventory slots holding guns, in keeping order: the gun in hand, then the remaining hotbar slots left to right. */
    public static List<Integer> gunSlots(Player p) {
        Inventory inv = p.getInventory();
        ItemStack hand = p.getMainHandItem();
        List<Integer> slots = new ArrayList<>();
        for (int i = 0; i < HOTBAR_SIZE; i++)
            if (inv.getItem(i).getItem() instanceof GunItem && inv.getItem(i) == hand) slots.add(i);
        for (int i = 0; i < HOTBAR_SIZE; i++)
            if (inv.getItem(i).getItem() instanceof GunItem && !slots.contains(i)) slots.add(i);
        return slots;
    }

    /** Guns {@code p} carries. */
    public static int count(Player p) {
        return gunSlots(p).size();
    }

    /** Main arms (long guns) {@code p} carries. */
    public static int mainArms(Player p) {
        int n = 0;
        Inventory inv = p.getInventory();
        for (int i : gunSlots(p))
            if (inv.getItem(i).getItem() instanceof GunItem g && g.spec().category().mainArm()) n++;
        return n;
    }

    private static boolean exempt(Player p) {
        return p.isCreative() || p.isSpectator();
    }

    private static int emptyStorage(Inventory inv) {
        for (int i = HOTBAR_SIZE; i < STORAGE_END; i++)
            if (inv.getItem(i).isEmpty()) return i;
        return -1;
    }

    @SubscribeEvent
    static void onPickup(ItemEntityPickupEvent.Pre event) {
        Player p = event.getPlayer();
        if (exempt(p) || !(event.getItemEntity().getItem().getItem() instanceof GunItem)) return;
        if (count(p) >= limit(p) && emptyStorage(p.getInventory()) < 0) {
            event.setCanPickup(net.minecraft.util.TriState.FALSE);
            tell(p);
        }
    }

    @SubscribeEvent
    static void onPlayerTick(PlayerTickEvent.Post event) {
        Player p = event.getEntity();
        if (p.level().isClientSide()) return;
        if (!exempt(p)) {
            List<Integer> guns = gunSlots(p);
            int limit = limit(p);
            if (guns.size() > limit) {
                Inventory inv = p.getInventory();
                for (int i : guns.subList(limit, guns.size())) {
                    int destination = emptyStorage(inv);
                    if (destination < 0) {
                        for (int j = HOTBAR_SIZE; j < STORAGE_END; j++) {
                            if (!(inv.getItem(j).getItem() instanceof GunItem)) { destination = j; break; }
                        }
                    }
                    if (destination >= 0) {
                        ItemStack displaced = inv.getItem(destination);
                        inv.setItem(destination, inv.getItem(i));
                        inv.setItem(i, displaced);
                        continue;
                    }
                    ItemStack stack = inv.removeItemNoUpdate(i);
                    if (!stack.isEmpty()) p.drop(stack, false, net.minecraft.util.Prediction.SERVER_ONLY);
                }
                tell(p);
            }
        }
        // two long guns in a heavy vest: the load slows you down
        AttributeInstance speed = p.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) return;
        boolean loaded = !exempt(p) && heavyVest(p) && mainArms(p) >= 2;
        boolean has = speed.hasModifier(LOAD_ID);
        if (loaded && !has) speed.addTransientModifier(LOAD);
        else if (!loaded && has) speed.removeModifier(LOAD_ID);
    }

    /** Whether the heavy-load slowdown is on {@code p} right now (read by tests). */
    public static boolean loaded(Player p) {
        AttributeInstance speed = p.getAttribute(Attributes.MOVEMENT_SPEED);
        return speed != null && speed.hasModifier(LOAD_ID);
    }

    private static void tell(Player p) {
        long now = p.level().getGameTime();
        Long last = TOLD.get(p);
        if (last != null && now - last < 40) return;
        TOLD.put(p, now);
        p.sendOverlayMessage(Component.literal("You can keep two guns in your hotbar"));
    }

    private GunCarry() {}
}
