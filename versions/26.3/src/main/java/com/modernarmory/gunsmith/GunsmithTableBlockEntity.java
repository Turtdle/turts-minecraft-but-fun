package com.modernarmory.gunsmith;

import com.modernarmory.registry.ModBlockEntities;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.Containers;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * The Gunsmith Table's workbench: the blueprint it is working to, the materials laid out on its
 * {@value Blueprint#SIZE}x{@value Blueprint#SIZE} grid, how far the work has got, and the finished item
 * waiting to be taken. All of it stays in the table: walking away keeps the materials and the progress, and
 * the work only goes on while someone has the table's Craft tab open. Breaking the table drops everything.
 */
public class GunsmithTableBlockEntity extends BlockEntity {
    public static final int OUTPUT = Blueprint.CELLS, SLOTS = Blueprint.CELLS + 1;
    /** Data slots shared with the Craft menu: work done (ticks), blueprint index (-1 = none). */
    public static final int DATA_PROGRESS = 0, DATA_RECIPE = 1, DATA_COUNT = 2;
    /** Vanilla saves a slot's number in one byte, so the slots are saved in pages of this many. */
    private static final int PAGE = 256;

    private final SimpleContainer items = new SimpleContainer(SLOTS) {
        @Override
        public void setChanged() {
            super.setChanged();
            GunsmithTableBlockEntity.this.setChanged();
        }
    };
    private int recipe = -1;
    private int progress;
    /** Players with the Craft tab open right now (not saved). */
    private int viewers;

    final ContainerData data = new ContainerData() {
        @Override
        public int get(int i) {
            return i == DATA_PROGRESS ? progress : recipe;
        }

        @Override
        public void set(int i, int v) {
            if (i == DATA_PROGRESS) progress = v;
            else recipe = v;
        }

        @Override
        public int getCount() {
            return DATA_COUNT;
        }
    };

    public GunsmithTableBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.GUNSMITH_TABLE.get(), pos, state);
    }

    public Container items() {
        return items;
    }

    public Blueprint blueprint() {
        return GunsmithingRecipes.get(recipe);
    }

    public int progress() {
        return progress;
    }

    void addViewer() {
        viewers++;
    }

    void removeViewer() {
        viewers = Math.max(0, viewers - 1);
    }

    // ---- what the player does -------------------------------------------------------------

    /**
     * Picks blueprint {@code index} and lays out what the player carries for it. Picking another blueprint
     * hands back what was on the grid first (and its progress is lost); picking the same one tops it up.
     */
    public void select(int index, Player player) {
        if (GunsmithingRecipes.get(index) == null) return;
        if (index != recipe) {
            returnGrid(player);
            recipe = index;
            progress = 0;
        }
        fill(player);
        if (blueprint().ticks() == 0) craftIfReady(); // attachments are made at once
        setChanged();
    }

    /** Use complete batches only. Check the bag after consumption, since a last ingredient can free a slot. */
    void makeAllAmmo(int index, Player player) {
        Blueprint b = GunsmithingRecipes.get(index);
        if (b == null || !b.ammo() || b.count() <= 0 || !items.getItem(OUTPUT).isEmpty()) return;
        int[] cells = java.util.stream.IntStream.range(0, Blueprint.CELLS).filter(i -> b.ingredient(i)!=null).toArray();
        if (cells.length == 0) return;
        if (index != recipe) {
            // Never spill a previous project's materials or cancel its timer on a bulk click.
            for (int i=0; i<Blueprint.CELLS; i++) if (!items.getItem(i).isEmpty()) {
                player.sendOverlayMessage(net.minecraft.network.chat.Component.literal("Clear the current project first."));
                return;
            }
            recipe = index;
            progress = 0;
            setChanged();
        }

        var inv = player.getInventory();
        var bag = inv.getNonEquipmentItems();
        var rounds = b.resultStack();
        int[] used = new int[bag.size()];
        while (true) {
            java.util.Arrays.fill(used, 0);
            for (int cell : cells) {
                Ingredient want = b.ingredient(cell);
                ItemStack laid = items.getItem(cell);
                if (!laid.isEmpty()) {
                    if (!want.test(laid)) return;
                    continue;
                }
                int slot = 0;
                while (slot < bag.size()) {
                    var stack = bag.get(slot);
                    if (stack.getCount() > used[slot] && want.test(stack)) break;
                    slot++;
                }
                if (slot == bag.size()) return;
                used[slot]++;
            }
            int room = 0;
            for (int i=0; i<bag.size() && room<b.count(); i++) {
                ItemStack stack = bag.get(i);
                if (stack.getCount()==used[i]) room += inv.getMaxStackSize(rounds);
                else if (ItemStack.isSameItemSameComponents(stack,rounds))
                    room += inv.getMaxStackSize(rounds)-stack.getCount();
            }
            if (room < b.count()) return;

            for (int cell : cells) if (!items.getItem(cell).isEmpty()) items.removeItem(cell,1);
            for (int i=0; i<used.length; i++) if (used[i]>0) inv.removeItem(i,used[i]);
            inv.add(rounds.copy());
            inv.setChanged();
        }
    }

    /** Hands everything on the grid back to the player; the blueprint stays picked, its progress starts over. */
    public void clear(Player player) {
        returnGrid(player);
        progress = 0;
        setChanged();
    }

    /** Fills each empty cell from the player's inventory with one of what goes there, if they have it. */
    private void fill(Player player) {
        Blueprint b = blueprint();
        if (b == null) return;
        var inv = player.getInventory();
        for (int cell = 0; cell < Blueprint.CELLS; cell++) {
            Ingredient want = b.ingredient(cell);
            if (want == null || !items.getItem(cell).isEmpty()) continue;
            for (int s = 0; s < inv.getNonEquipmentItems().size(); s++) {
                ItemStack st = inv.getNonEquipmentItems().get(s);
                if (!st.isEmpty() && want.test(st)) {
                    items.setItem(cell, st.split(1));
                    break;
                }
            }
        }
        inv.setChanged();
    }

    private void returnGrid(Player player) {
        for (int cell = 0; cell < Blueprint.CELLS; cell++) {
            ItemStack st = items.removeItemNoUpdate(cell);
            if (st.isEmpty()) continue;
            if (!player.getInventory().add(st)) player.drop(st, false, net.minecraft.util.Prediction.SERVER_ONLY); // 26.x: drop takes a Prediction
        }
        items.setChanged();
    }

    // ---- the work -------------------------------------------------------------------------

    /** Every cell of the blueprint holds what it should. */
    public boolean complete() {
        Blueprint b = blueprint();
        if (b == null) return false;
        for (int cell = 0; cell < Blueprint.CELLS; cell++) {
            Ingredient want = b.ingredient(cell);
            if (want != null && !want.test(items.getItem(cell))) return false;
        }
        return true;
    }

    /** There is room in the output for one more batch of the blueprint's item. */
    public boolean outputFree() {
        Blueprint b = blueprint();
        ItemStack out = items.getItem(OUTPUT);
        if (b == null) return false;
        if (out.isEmpty()) return true;
        return ItemStack.isSameItemSameComponents(out, b.resultStack()) && out.getCount() + b.count() <= out.getMaxStackSize();
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, GunsmithTableBlockEntity table) {
        table.tick();
    }

    private void tick() {
        Blueprint b = blueprint();
        if (viewers <= 0 || b == null || b.ticks() == 0 || !complete() || !outputFree()) return;
        if (++progress >= b.ticks()) craft();
        setChanged();
    }

    private void craftIfReady() {
        if (complete() && outputFree()) craft();
    }

    /** The materials are used up and the item lands in the output. */
    private void craft() {
        Blueprint b = blueprint();
        for (int cell = 0; cell < Blueprint.CELLS; cell++) if (b.ingredient(cell) != null) items.setItem(cell, ItemStack.EMPTY);
        ItemStack out = items.getItem(OUTPUT);
        if (out.isEmpty()) items.setItem(OUTPUT, b.resultStack());
        else out.grow(b.count());
        progress = 0;
        items.setChanged();
    }

    /** The table was broken: drop the materials and the finished item (26.x: the block entity's own hook). */
    @Override
    public void preRemoveSideEffects(BlockPos pos, BlockState state) {
        if (level != null) Containers.dropContents(level, pos, items);
    }

    // ---- saving -----------------------------------------------------------------------------

    /**
     * Tables saved before the pages existed wrapped the output's number round to a grid cell (1.21.1). Put a
     * finished item found there back in the output.
     */
    private void rescueOutput() {
        Blueprint b = blueprint();
        int wrapped = OUTPUT % PAGE;
        ItemStack st = items.getItem(wrapped);
        if (b == null || st.isEmpty() || !items.getItem(OUTPUT).isEmpty() || !st.is(b.resultStack().getItem())) return;
        Ingredient want = b.ingredient(wrapped);
        if (want != null && want.test(st)) return;
        items.setItem(wrapped, ItemStack.EMPTY);
        items.setItem(OUTPUT, st);
    }

    @Override
    protected void saveAdditional(ValueOutput tag) { // 26.x: ValueOutput / ValueInput instead of CompoundTag
        super.saveAdditional(tag);
        for (int from = 0; from < SLOTS; from += PAGE) {
            NonNullList<ItemStack> list = NonNullList.withSize(Math.min(PAGE, SLOTS - from), ItemStack.EMPTY);
            for (int i = 0; i < list.size(); i++) list.set(i, items.getItem(from + i));
            ContainerHelper.saveAllItems(from == 0 ? tag : tag.child("Slots" + from), list);
        }
        Blueprint b = blueprint();
        if (b != null) tag.putString("Blueprint", b.id()); // by item id: survives the list changing between versions
        tag.putInt("Progress", progress);
    }

    @Override
    protected void loadAdditional(ValueInput tag) {
        super.loadAdditional(tag);
        for (int from = 0; from < SLOTS; from += PAGE) {
            NonNullList<ItemStack> list = NonNullList.withSize(Math.min(PAGE, SLOTS - from), ItemStack.EMPTY);
            ContainerHelper.loadAllItems(from == 0 ? tag : tag.childOrEmpty("Slots" + from), list);
            for (int i = 0; i < list.size(); i++) items.setItem(from + i, list.get(i));
        }
        recipe = tag.getString("Blueprint").map(GunsmithingRecipes::indexOf).orElse(-1);
        progress = tag.getIntOr("Progress", 0);
        rescueOutput();
    }
}
