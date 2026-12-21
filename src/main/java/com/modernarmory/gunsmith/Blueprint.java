package com.modernarmory.gunsmith;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Supplier;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;

/**
 * What one gun or attachment takes to make at the Gunsmith Table: a drawing of it on the table's
 * {@value #SIZE} x {@value #SIZE} grid, one material per cell (tools/datagen/gunsmithing.py), and how long
 * the finished grid takes to work into the item.
 *
 * @param id     the result's item id path ("m4", "red_dot"); stored in the table to remember its job
 * @param result the item made
 * @param ticks  working time once every cell is filled (0 = made at once)
 * @param count  how many it makes at a time (ammo: 8)
 * @param cells  {@value #SIZE}x{@value #SIZE} letters, row by row ('.' = empty), keys of {@code key}
 * @param key    letter -> what goes in such a cell
 */
public record Blueprint(String id, Supplier<? extends Item> result, int ticks, int count, char[] cells, Map<Character, Ingredient> key) {
    public static final int SIZE = 18, CELLS = SIZE * SIZE;

    /** What goes in cell {@code index} (row-major), or null for an empty cell. */
    public Ingredient ingredient(int index) {
        return key.get(cells[index]);
    }

    public char letter(int index) {
        return cells[index];
    }

    public boolean ammo() {
        return ticks == 0 && result.get() instanceof com.modernarmory.item.AmmoItem;
    }

    public ItemStack resultStack() {
        return new ItemStack(result.get(), count);
    }

    /** How many cells of each letter, in the order the key lists them (the materials list). */
    public Map<Character, Integer> counts() {
        Map<Character, Integer> out = new LinkedHashMap<>();
        for (Character k : key.keySet()) {
            int n = 0;
            for (char c : cells) if (c == k) n++;
            if (n > 0) out.put(k, n);
        }
        return out;
    }

    /** All the cells it fills. */
    public int size() {
        int n = 0;
        for (char c : cells) if (key.containsKey(c)) n++;
        return n;
    }
}
