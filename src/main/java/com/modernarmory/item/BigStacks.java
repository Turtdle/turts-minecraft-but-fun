package com.modernarmory.item;

/**
 * Ammo stacks to {@value #MAX}. Minecraft caps every stack at 99 in three places, which the mod's mixins
 * (com.modernarmory.mixin) raise to this: the range an item's max stack size and a saved stack's count are
 * checked against (ExtraCodecs.intRange(1, 99)), and the slots of the player's inventory, block containers
 * (chests, barrels, shulker boxes, hoppers...) and simple containers (ender chest, menus). Other items keep their
 * own limit (64, 16, 1): a slot holds min(container, item).
 */
public final class BigStacks {
    public static final int MAX = 999;

    private BigStacks() {}
}
