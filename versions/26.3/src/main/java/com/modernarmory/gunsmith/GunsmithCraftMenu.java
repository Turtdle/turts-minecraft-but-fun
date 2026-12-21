package com.modernarmory.gunsmith;

import com.modernarmory.block.GunsmithTableBlock;
import com.modernarmory.registry.ModBlocks;
import com.modernarmory.registry.ModMenus;

import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/**
 * The Gunsmith Table's Craft tab. Pick a gun or attachment from the list and the table lays out what you
 * carry for it on its {@value Blueprint#SIZE}x{@value Blueprint#SIZE} grid (what is missing shows faded);
 * once every cell is filled a gun takes {@link GunsmithingRecipes#GUN_TICKS} ticks of work while the tab is
 * open, an attachment is made at once. The materials and the progress stay in the table
 * ({@link GunsmithTableBlockEntity}).
 *
 * <p>The grid cells are menu slots so the client is kept in sync, but nobody can click them: the list
 * and the Clear button are the only way in and out. Buttons (clickMenuButton): a blueprint's index picks
 * it, {@link #BUTTON_CLEAR}, {@link #BUTTON_ATTACHMENTS} switches to the Attachments tab.
 */
public class GunsmithCraftMenu extends AbstractContainerMenu {
    public static final int BUTTON_CLEAR = 125, BUTTON_ATTACHMENTS = 126;
    /** Layout, GUI pixels from the window's top-left (the screen draws the same). */
    public static final int WIDTH = 440, HEIGHT = 206;
    public static final int LIST_X = 7, LIST_Y = 18, LIST_COLS = 4, LIST_ROWS = 8, LIST_CELL = 20;
    public static final int GRID_X = 104, GRID_Y = 18, CELL = 9;
    public static final int OUT_X = 278, OUT_Y = 34;
    public static final int INV_X = 270, INV_Y = 122, HOTBAR_Y = 180;

    public static final int OUTPUT_SLOT = Blueprint.CELLS, INV_START = OUTPUT_SLOT + 1, INV_END = INV_START + 36;

    private final Container items;
    private final ContainerData data;
    private final ContainerLevelAccess access;
    private final GunsmithTableBlockEntity table; // server side only

    /** Client side: the contents arrive from the server. */
    public GunsmithCraftMenu(int id, Inventory inv) {
        this(id, inv, new SimpleContainer(GunsmithTableBlockEntity.SLOTS),
                new SimpleContainerData(GunsmithTableBlockEntity.DATA_COUNT), ContainerLevelAccess.NULL, null);
    }

    public GunsmithCraftMenu(int id, Inventory inv, GunsmithTableBlockEntity table) {
        this(id, inv, table.items(), table.data, ContainerLevelAccess.create(table.getLevel(), table.getBlockPos()), table);
        table.addViewer();
    }

    private GunsmithCraftMenu(int id, Inventory inv, Container items, ContainerData data, ContainerLevelAccess access,
                              GunsmithTableBlockEntity table) {
        super(ModMenus.GUNSMITH_CRAFT.get(), id);
        this.items = items;
        this.data = data;
        this.access = access;
        this.table = table;
        for (int cell = 0; cell < Blueprint.CELLS; cell++)
            addSlot(new GridSlot(items, cell, GRID_X + (cell % Blueprint.SIZE) * CELL, GRID_Y + (cell / Blueprint.SIZE) * CELL));
        addSlot(new OutputSlot(items, OUT_X, OUT_Y));
        for (int r = 0; r < 3; r++)
            for (int c = 0; c < 9; c++)
                addSlot(new Slot(inv, c + r * 9 + 9, INV_X + c * 18, INV_Y + r * 18));
        for (int c = 0; c < 9; c++)
            addSlot(new Slot(inv, c, INV_X + c * 18, HOTBAR_Y));
        addDataSlots(data);
    }

    /** The picked blueprint, or null. */
    public Blueprint blueprint() {
        return GunsmithingRecipes.get(data.get(GunsmithTableBlockEntity.DATA_RECIPE));
    }

    public int recipeIndex() {
        return data.get(GunsmithTableBlockEntity.DATA_RECIPE);
    }

    /** Work done on the blueprint, ticks. */
    public int progress() {
        return data.get(GunsmithTableBlockEntity.DATA_PROGRESS);
    }

    /** What is on grid cell {@code cell}. */
    public ItemStack cell(int cell) {
        return items.getItem(cell);
    }

    public ItemStack output() {
        return items.getItem(GunsmithTableBlockEntity.OUTPUT);
    }

    public static int recipeButton(int index, boolean shift) {
        var b = GunsmithingRecipes.get(index);
        return shift && b != null && b.ammo() ? BUTTON_ATTACHMENTS + 1 + index : index;
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (table == null) return false;
        if (id == BUTTON_CLEAR) table.clear(player);
        else if (id == BUTTON_ATTACHMENTS) access.execute((level, pos) -> GunsmithTableBlock.openAttachments(player, level, pos));
        else if (id > BUTTON_ATTACHMENTS) {
            int index = id - BUTTON_ATTACHMENTS - 1;
            var b = GunsmithingRecipes.get(index);
            if (b == null || !b.ammo()) return false;
            if (output().isEmpty()) table.makeAllAmmo(index, player);
            else if (index == recipeIndex() && ItemStack.isSameItemSameComponents(output(),b.resultStack()))
                quickMoveStack(player, OUTPUT_SLOT);
        } else table.select(id, player);
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem() || index < OUTPUT_SLOT) return ItemStack.EMPTY;
        ItemStack stack = slot.getItem(), copy = stack.copy();
        if (index == OUTPUT_SLOT) {
            if (!moveItemStackTo(stack, INV_START, INV_END, true)) return ItemStack.EMPTY;
            slot.onTake(player, copy);
        } else if (index < INV_START + 27) {          // backpack -> hotbar
            if (!moveItemStackTo(stack, INV_START + 27, INV_END, false)) return ItemStack.EMPTY;
        } else if (!moveItemStackTo(stack, INV_START, INV_START + 27, false)) { // hotbar -> backpack
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) slot.set(ItemStack.EMPTY);
        else slot.setChanged();
        if (table != null && index == OUTPUT_SLOT && stack.isEmpty() && blueprint() != null
                && blueprint().ammo() && ItemStack.isSameItemSameComponents(copy,blueprint().resultStack()))
            table.makeAllAmmo(recipeIndex(), player);
        return copy;
    }

    @Override
    public boolean stillValid(Player player) {
        return stillValid(access, player, ModBlocks.GUNSMITH_TABLE.get());
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        if (table != null) table.removeViewer();
    }

    /** A grid cell: shown by the screen, kept in sync, never clicked. */
    private static final class GridSlot extends Slot {
        GridSlot(Container c, int index, int x, int y) {
            super(c, index, x, y);
        }

        @Override
        public boolean isActive() {
            return false;
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return false;
        }

        @Override
        public boolean mayPickup(Player player) {
            return false;
        }
    }

    private static final class OutputSlot extends Slot {
        OutputSlot(Container c, int x, int y) {
            super(c, GunsmithTableBlockEntity.OUTPUT, x, y);
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return false;
        }
    }
}
