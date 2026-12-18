package com.modernarmory.gun;

import com.modernarmory.item.GunItem;

import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** The HUD and reloads use the same storage order, including rows appended by Black Hole. */
public final class AmmoInventory {
    private AmmoInventory() {}

    // Equipment sits between the main inventory and any extra storage. Leave the offhand alone too.
    private static int nextSlot(int slot) {
        return slot + 1 == Inventory.INVENTORY_SIZE ? Inventory.SLOT_OFFHAND + 1 : slot + 1;
    }

    public static int count(Inventory inventory, GunItem gun) {
        int carried = 0;
        for (int i = 0, size = inventory.getContainerSize(); i < size; i = nextSlot(i)) {
            ItemStack stack = inventory.getItem(i);
            if (gun.isAmmo(stack)) carried += stack.getCount();
        }
        return carried;
    }

    /** The first compatible stack decides between ball and tracer rounds. */
    public static Item first(Inventory inventory, GunItem gun) {
        for (int i = 0, size = inventory.getContainerSize(); i < size; i = nextSlot(i)) {
            ItemStack stack = inventory.getItem(i);
            if (gun.isAmmo(stack)) return stack.getItem();
        }
        return null;
    }

    /** A load can span multiple stacks but never mixes ammunition types. */
    public static int take(Inventory inventory, Item kind, int want) {
        if (kind == null) return 0;
        int got = 0;
        for (int i = 0, size = inventory.getContainerSize(); i < size && got < want; i = nextSlot(i)) {
            if (inventory.getItem(i).is(kind)) got += inventory.removeItem(i, want - got).getCount();
        }
        return got;
    }
}
