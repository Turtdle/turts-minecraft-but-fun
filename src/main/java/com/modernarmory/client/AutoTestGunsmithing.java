package com.modernarmory.client;

import static com.modernarmory.client.AutoTest.at;
import static com.modernarmory.client.AutoTest.cmd;
import static com.modernarmory.client.AutoTest.look;
import static com.modernarmory.client.AutoTest.shot;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

import com.modernarmory.ModernArmory;
import com.modernarmory.block.GunsmithTableBlock;
import com.modernarmory.gunsmith.Blueprint;
import com.modernarmory.gunsmith.GunsmithCraftMenu;
import com.modernarmory.gunsmith.GunsmithTableBlockEntity;
import com.modernarmory.gunsmith.GunsmithingRecipes;
import com.modernarmory.menu.GunsmithMenu;
import com.modernarmory.registry.ModItems;

import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;

/**
 * Making guns at the Gunsmith Table ("gunsmithing" section), in survival:
 * <ul>
 *   <li>No ordinary crafting recipe makes a gun or attachment any more; the table's own recipe is 3 steel / 3
 *       leather / 3 planks.</li>
 *   <li>Picking the M4 lays the materials out on the grid (autotest_gunsmith_craft_m4), the work runs while the
 *       Craft tab is open (autotest_gunsmith_working), stops when it is closed and carries on where it was when it
 *       is opened again, and after 15 s an M4 is waiting (autotest_gunsmith_done).</li>
 *   <li>A red dot is made at once, and a seed, redstone and copper make 8 rounds of 5.56 (autotest_gunsmith_ammo). The tabs switch between Craft and Attachments (autotest_gunsmith_attachments_tab).</li>
 * </ul>
 */
final class AutoTestGunsmithing {
    static final int LENGTH = 440; // the big-stack checks run inside it, right after the ammo
    private static final BlockPos TABLE = new BlockPos(0, -60, -2);
    private static final List<String> results = new ArrayList<>();
    private static int progressAtClose = -1, progressAfterWait = -1;

    static void script(int t0) {
        at(t0, () -> {
            results.clear();
            cmd("gamemode survival"); cmd("clear @s"); cmd("time set noon"); cmd("tp @s 0.5 -60 0.5 180 30");
            cmd("setblock 0 -60 -2 turtsarmory:gunsmith_table");
            for (String i : new String[] {"turtsarmory:steel_ingot", "turtsarmory:steel_nugget", "turtsarmory:polymer", "minecraft:wheat_seeds", "minecraft:redstone",
                    "minecraft:leather", "minecraft:oak_planks", "minecraft:glass_pane", "minecraft:copper_ingot"})
                cmd("give @s " + i + " 64");
        });
        at(t0 + 6, () -> look(180, 30));
        at(t0 + 8, AutoTestGunsmithing::checkRecipes);
        at(t0 + 10, () -> onServer(sp -> GunsmithTableBlock.openCraft(sp, sp.level(), TABLE)));
        at(t0 + 16, () -> press(GunsmithingRecipes.indexOf("m4")));
        at(t0 + 22, () -> {
            boolean open = menu() != null;
            check("Craft tab opens on the table", open, "");
            if (!open) return;
            Blueprint b = menu().blueprint();
            check("picking the M4 lays out every material", b != null && b.id().equals("m4") && missing(b) == 0,
                    b == null ? "nothing picked" : missing(b) + " of " + b.size() + " cells missing");
        });
        at(t0 + 24, () -> shot("gunsmith_craft_m4"));
        at(t0 + 120, () -> shot("gunsmith_working"));
        at(t0 + 122, () -> {
            check("work runs while the tab is open", menu() != null && menu().progress() > 80, "progress " + (menu() == null ? -1 : menu().progress()));
            Minecraft.getInstance().player.closeContainer();
        });
        at(t0 + 126, () -> onServer(sp -> progressAtClose = table(sp).progress()));
        at(t0 + 170, () -> onServer(sp -> progressAfterWait = table(sp).progress()));
        at(t0 + 172, () -> {
            check("walking away keeps the progress and stops the work", progressAtClose > 80 && progressAfterWait == progressAtClose,
                    progressAtClose + " ticks at close, " + progressAfterWait + " after 2 s away");
            onServer(sp -> GunsmithTableBlock.openCraft(sp, sp.level(), TABLE));
        });
        at(t0 + 380, () -> {
            ItemStack out = menu() == null ? ItemStack.EMPTY : menu().output();
            check("after 15 s of work an M4 is waiting", out.getItem() == item("m4"), out.toString());
            check("the materials were used up", menu() != null && empty(menu()), "");
        });
        at(t0 + 382, () -> shot("gunsmith_done"));
        at(t0 + 384, () -> Minecraft.getInstance().gameMode.handleInventoryMouseClick(menu().containerId, GunsmithCraftMenu.OUTPUT_SLOT, 0,
                ClickType.QUICK_MOVE, Minecraft.getInstance().player));
        at(t0 + 388, () -> {
            check("the M4 goes into the inventory", Minecraft.getInstance().player.getInventory().countItem(item("m4")) == 1, "");
            press(GunsmithingRecipes.indexOf("red_dot"));
        });
        at(t0 + 394, () -> {
            ItemStack out = menu() == null ? ItemStack.EMPTY : menu().output();
            check("a red dot is made at once", out.getItem() == ModItems.ATTACHMENTS.get("red_dot").get(), out.toString());
        });
        at(t0 + 396, () -> shot("gunsmith_red_dot"));
        at(t0 + 398, () -> takeOutput());
        at(t0 + 400, () -> press(GunsmithingRecipes.indexOf("ammo_556")));
        at(t0 + 406, () -> {
            ItemStack out = menu() == null ? ItemStack.EMPTY : menu().output();
            check("a seed, redstone and copper make 8 rounds of 5.56", out.getItem() == item("ammo_556") && out.getCount() == 8, out.toString());
            shot("gunsmith_ammo");
            takeOutput();                                       // the 8 rounds into the inventory...
            cmd("give @s turtsarmory:ammo_556 991");           // ... + 991 = 999: one full stack
            cmd("setblock 2 -60 -2 minecraft:chest");
        });
        at(t0 + 407, () -> onServer(AutoTestGunsmithing::checkBigStacks));
        at(t0 + 408, () -> press(GunsmithCraftMenu.BUTTON_ATTACHMENTS));
        at(t0 + 414, () -> {
            check("the Attachments tab opens", Minecraft.getInstance().player.containerMenu instanceof GunsmithMenu, "");
            shot("gunsmith_attachments_tab");
        });
        at(t0 + 416, () -> press(GunsmithMenu.BUTTON_CRAFT));
        at(t0 + 422, () -> {
            check("and back to Craft", menu() != null, "");
            Minecraft.getInstance().player.closeContainer();
            long passed = results.stream().filter(r -> r.endsWith("PASS")).count();
            ModernArmory.LOGGER.info("[autotest] gunsmithing: {} of {} checks -> {}", passed, results.size(),
                    passed == results.size() ? "PASS" : "FAIL");
            cmd("gamemode creative");
        });
    }

    /** No ordinary recipe makes a gun or an attachment; the table's own recipe takes steel, leather and planks. */
    private static void checkRecipes() {
        var recipes = Minecraft.getInstance().level.getRecipeManager().getRecipes();
        var access = Minecraft.getInstance().level.registryAccess();
        List<String> leftover = new ArrayList<>();
        boolean tableOk = false;
        for (var holder : recipes) {
            Item out = holder.value().getResultItem(access).getItem();
            String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(out).getPath();
            if (GunsmithingRecipes.indexOf(id) >= 0) leftover.add(holder.id().toString());
            if (out == ModItems.GUNSMITH_TABLE.get()) {
                var ings = holder.value().getIngredients();
                tableOk = ings.size() == 9 && ings.get(0).test(new ItemStack(ModItems.STEEL_INGOT.get()))
                        && ings.get(3).test(new ItemStack(net.minecraft.world.item.Items.LEATHER))
                        && ings.get(6).test(new ItemStack(net.minecraft.world.item.Items.BIRCH_PLANKS));
            }
        }
        check("no crafting recipe makes a gun, attachment or ammo", leftover.isEmpty(), leftover.toString());
        check("the table is 3 steel / 3 leather / 3 planks", tableOk, "");
        check("the table makes every gun, attachment and kind of ammo", GunsmithingRecipes.all().size() == com.modernarmory.gun.Guns.all().size()
                + ModItems.ATTACHMENTS.size() + ModItems.ammo().size() + ModItems.tracerAmmo().size(), GunsmithingRecipes.all().size() + " blueprints");
    }

    /** Shift-clicks the finished item out of the table. */
    private static void takeOutput() {
        var mc = Minecraft.getInstance();
        mc.gameMode.handleInventoryMouseClick(menu().containerId, GunsmithCraftMenu.OUTPUT_SLOT, 0, ClickType.QUICK_MOVE, mc.player);
    }

    /** Ammo stacks to 999: in one inventory slot, in a chest slot, and through saving (ItemStack.CODEC). */
    private static void checkBigStacks(ServerPlayer sp) {
        var ammo = item("ammo_556");
        int biggest = 0;
        for (ItemStack st : sp.getInventory().items) if (st.getItem() == ammo) biggest = Math.max(biggest, st.getCount());
        check("ammo stacks to 999 in one inventory slot", biggest == 999, "biggest stack " + biggest);
        var chest = (net.minecraft.world.Container) sp.level().getBlockEntity(new BlockPos(2, -60, -2));
        ItemStack big = new ItemStack(ammo, 999);
        check("a chest slot holds 999", chest != null && chest.getMaxStackSize(big) == 999, chest == null ? "no chest" : "" + chest.getMaxStackSize(big));
        var ops = sp.level().registryAccess().createSerializationContext(net.minecraft.nbt.NbtOps.INSTANCE);
        var saved = ItemStack.CODEC.encodeStart(ops, big).result();
        int back = saved.flatMap(t -> ItemStack.CODEC.parse(ops, t).result()).map(ItemStack::getCount).orElse(-1);
        check("a stack of 999 survives saving", back == 999, "saved and loaded: " + back);
        check("other items still stop at 64", new ItemStack(net.minecraft.world.item.Items.DIRT, 1).getMaxStackSize() == 64
                && sp.getInventory().getMaxStackSize(new ItemStack(net.minecraft.world.item.Items.DIRT)) == 64, "");
    }

    private static GunsmithCraftMenu menu() {
        return Minecraft.getInstance().player.containerMenu instanceof GunsmithCraftMenu m ? m : null;
    }

    private static int missing(Blueprint b) {
        int n = 0;
        for (int cell = 0; cell < Blueprint.CELLS; cell++) {
            Ingredient want = b.ingredient(cell);
            if (want != null && !want.test(menu().cell(cell))) n++;
        }
        return n;
    }

    private static boolean empty(GunsmithCraftMenu m) {
        for (int cell = 0; cell < Blueprint.CELLS; cell++) if (!m.cell(cell).isEmpty()) return false;
        return true;
    }

    private static Item item(String id) {
        return net.minecraft.core.registries.BuiltInRegistries.ITEM.get(ModernArmory.id(id));
    }

    private static void press(int button) {
        var mc = Minecraft.getInstance();
        mc.gameMode.handleInventoryButtonClick(mc.player.containerMenu.containerId, button);
    }

    private static GunsmithTableBlockEntity table(ServerPlayer sp) {
        return (GunsmithTableBlockEntity) sp.level().getBlockEntity(TABLE);
    }

    private static void onServer(Consumer<ServerPlayer> r) {
        var server = Minecraft.getInstance().getSingleplayerServer();
        server.execute(() -> r.accept(server.getPlayerList().getPlayers().get(0)));
    }

    private static void check(String what, boolean ok, String detail) {
        String line = what + (detail.isEmpty() ? "" : " (" + detail + ")") + " -> " + (ok ? "PASS" : "FAIL");
        results.add(line);
        ModernArmory.LOGGER.info("[autotest] gunsmithing {}", line);
    }

    private AutoTestGunsmithing() {}
}
