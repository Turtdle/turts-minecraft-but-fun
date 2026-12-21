package com.modernarmory.client;

import static com.modernarmory.gunsmith.GunsmithCraftMenu.CELL;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.GRID_X;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.GRID_Y;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.LIST_CELL;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.LIST_COLS;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.LIST_ROWS;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.LIST_X;
import static com.modernarmory.gunsmith.GunsmithCraftMenu.LIST_Y;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import com.modernarmory.gunsmith.Blueprint;
import com.modernarmory.gunsmith.GunsmithCraftMenu;
import com.modernarmory.gunsmith.GunsmithingRecipes;

import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;

/**
 * The Gunsmith Table's Craft tab. Left: everything the table makes (guns, then attachments), scrolled with the
 * wheel or the bar. Middle: the picked blueprint on its 18x18 grid, materials the table holds drawn in full,
 * the ones still missing faded. Right: the item, the work bar, the materials list with what you still need,
 * Clear, and your inventory. The window is wide; on a small screen (or a big GUI scale) it is drawn smaller
 * so it always fits.
 *
 * <p>26.x: the background is extracted at full size (extractBackground) and the window inside a scaled pose;
 * tooltips are queued (setTooltipForNextFrame) and drawn later without that pose, so they get real coordinates.
 */
public class GunsmithCraftScreen extends AbstractContainerScreen<GunsmithCraftMenu> {
    private static final int PANEL = 0xFFC6C6C6, DARK = 0xFF555555, LIGHT = 0xFFFFFFFF, SLOT = 0xFF8B8B8B, SLOT_DARK = 0xFF373737;
    private static final int PAPER = 0xFF1D3A5C, PAPER_LINE = 0xFF2C5480, GHOST = 0xB01D3A5C, TEXT = 0xFF404040;
    private static final int BAR_X = 306, BAR_Y = 42, BAR_W = 124, MAT_Y = 72, CLEAR_X = 306, CLEAR_Y = 53;
    private static final int SCROLL_X = LIST_X + LIST_COLS * LIST_CELL + 2, SCROLL_W = 6;
    /** Drawn at this size so the window fits the screen (1 = full size). */
    private float scale = 1f;
    private int scroll;
    private boolean draggingBar;
    private final Map<Ingredient, ItemStack> shown = new IdentityHashMap<>();

    public GunsmithCraftScreen(GunsmithCraftMenu menu, Inventory inv, Component title) {
        super(menu, inv, title, GunsmithCraftMenu.WIDTH, GunsmithCraftMenu.HEIGHT);
        inventoryLabelX = GunsmithCraftMenu.INV_X;
        inventoryLabelY = GunsmithCraftMenu.INV_Y - 10;
    }

    // ---- fitting the window on the screen: everything below works in "window" coordinates --------

    @Override
    protected void init() {
        scale = Math.min(1f, Math.min((width - 8f) / imageWidth, (height - 8f) / (imageHeight + GunsmithTabs.H)));
        super.init();
        leftPos = (int) ((width / scale - imageWidth) / 2);
        topPos = (int) ((height / scale - imageHeight + GunsmithTabs.H) / 2);
        clearWidgets();
        addRenderableWidget(Button.builder(Component.literal("Clear"), b -> press(GunsmithCraftMenu.BUTTON_CLEAR))
                .bounds(leftPos + CLEAR_X, topPos + CLEAR_Y, 44, 14).build());
    }

    private double v(double x) {
        return x / scale;
    }

    private int real(int x) {
        return (int) (x * scale);
    }

    private MouseButtonEvent v(MouseButtonEvent e) {
        return new MouseButtonEvent(v(e.x()), v(e.y()), e.buttonInfo());
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractBackground(g, mouseX, mouseY, partialTick); // darkening / blur over the whole screen
        g.pose().pushMatrix();
        g.pose().scale(scale, scale);
        drawWindow(g, (int) v(mouseX), (int) v(mouseY));
        g.pose().popMatrix();
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        g.pose().pushMatrix();
        g.pose().scale(scale, scale);
        super.extractRenderState(g, (int) v(mouseX), (int) v(mouseY), partialTick);
        g.pose().popMatrix();
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent event, boolean doubleClick) {
        double mx = v(event.x()), my = v(event.y());
        // 26.x numbers mouse buttons like AbstractContainerScreen.getContainerClickButton: 1 = left
        boolean left = event.button() == 1 || event.button() == 0;
        if (GunsmithTabs.at(leftPos, topPos, mx, my) == GunsmithTabs.ATTACHMENTS) {
            press(GunsmithCraftMenu.BUTTON_ATTACHMENTS);
            return true;
        }
        int r = recipeAt(mx, my);
        if (r >= 0 && left) {
            press(GunsmithCraftMenu.recipeButton(r, event.hasShiftDown()));
            return true;
        }
        if (overBar(mx, my)) {
            draggingBar = true;
            dragBar(my);
            return true;
        }
        return super.mouseClicked(v(event), doubleClick);
    }

    @Override
    public boolean mouseReleased(MouseButtonEvent event) {
        draggingBar = false;
        return super.mouseReleased(v(event));
    }

    @Override
    public boolean mouseDragged(MouseButtonEvent event, double dx, double dy) {
        if (draggingBar) {
            dragBar(v(event.y()));
            return true;
        }
        return super.mouseDragged(v(event), dx / scale, dy / scale);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double sx, double sy) {
        double mx = v(mouseX), my = v(mouseY);
        if (mx >= leftPos + LIST_X && mx < leftPos + SCROLL_X + SCROLL_W && my >= topPos + LIST_Y && my < topPos + LIST_Y + LIST_ROWS * LIST_CELL) {
            scroll = Mth.clamp(scroll - (int) Math.signum(sy), 0, maxScroll());
            return true;
        }
        return super.mouseScrolled(mx, my, sx, sy);
    }

    @Override
    public void mouseMoved(double mouseX, double mouseY) {
        super.mouseMoved(v(mouseX), v(mouseY));
    }

    private void press(int button) {
        minecraft.gameMode.handleInventoryButtonClick(menu.containerId, button);
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1.0f));
    }

    // ---- the recipe list -------------------------------------------------------------------------

    private int rows() {
        return (GunsmithingRecipes.all().size() + LIST_COLS - 1) / LIST_COLS;
    }

    private int maxScroll() {
        return Math.max(0, rows() - LIST_ROWS);
    }

    /** The blueprint index under the mouse, or -1. */
    private int recipeAt(double mx, double my) {
        int x = (int) Math.floor((mx - leftPos - LIST_X) / LIST_CELL), y = (int) Math.floor((my - topPos - LIST_Y) / LIST_CELL);
        if (mx < leftPos + LIST_X || my < topPos + LIST_Y || x < 0 || x >= LIST_COLS || y < 0 || y >= LIST_ROWS) return -1;
        int i = (y + scroll) * LIST_COLS + x;
        return i < GunsmithingRecipes.all().size() ? i : -1;
    }

    private boolean overBar(double mx, double my) {
        return maxScroll() > 0 && mx >= leftPos + SCROLL_X && mx < leftPos + SCROLL_X + SCROLL_W
                && my >= topPos + LIST_Y && my < topPos + LIST_Y + LIST_ROWS * LIST_CELL;
    }

    private void dragBar(double my) {
        double f = (my - topPos - LIST_Y) / (LIST_ROWS * LIST_CELL);
        scroll = Mth.clamp((int) Math.round(f * maxScroll()), 0, maxScroll());
    }

    // ---- drawing ------------------------------------------------------------------------------

    private void drawWindow(GuiGraphicsExtractor g, int mouseX, int mouseY) {
        int x0 = leftPos, y0 = topPos;
        GunsmithTabs.render(g, font, x0, y0, GunsmithTabs.CRAFT, mouseX, mouseY);
        bevel(g, x0, y0, x0 + imageWidth, y0 + imageHeight, PANEL);
        renderList(g, mouseX, mouseY);
        renderGrid(g);
        renderJob(g);
        for (Slot s : menu.slots) if (s.isActive()) slot(g, leftPos + s.x - 1, topPos + s.y - 1);
        int ox = leftPos + GunsmithCraftMenu.OUT_X, oy = topPos + GunsmithCraftMenu.OUT_Y;
        g.fill(ox - 5, oy - 5, ox + 21, oy + 21, SLOT_DARK);   // the big output frame
        g.fill(ox - 4, oy - 4, ox + 21, oy + 21, LIGHT);
        g.fill(ox - 4, oy - 4, ox + 20, oy + 20, SLOT);
    }

    private void renderList(GuiGraphicsExtractor g, int mouseX, int mouseY) {
        List<Blueprint> all = GunsmithingRecipes.all();
        int hovered = recipeAt(mouseX, mouseY);
        for (int row = 0; row < LIST_ROWS; row++) {
            for (int col = 0; col < LIST_COLS; col++) {
                int i = (row + scroll) * LIST_COLS + col;
                int x = leftPos + LIST_X + col * LIST_CELL, y = topPos + LIST_Y + row * LIST_CELL;
                slot(g, x, y);
                if (i >= all.size()) continue;
                if (i == menu.recipeIndex()) g.fill(x + 1, y + 1, x + 17, y + 17, 0xFF4E8F4E);
                else if (i == hovered) g.fill(x + 1, y + 1, x + 17, y + 17, 0xFFA0A0A0);
                g.item(all.get(i).resultStack(), x + 1, y + 1);
            }
        }
        int bx = leftPos + SCROLL_X, by0 = topPos + LIST_Y, h = LIST_ROWS * LIST_CELL - 2;
        g.fill(bx, by0, bx + SCROLL_W, by0 + h, SLOT_DARK);
        int thumb = Math.max(12, h * LIST_ROWS / Math.max(LIST_ROWS, rows()));
        int ty = by0 + (maxScroll() == 0 ? 0 : (h - thumb) * scroll / maxScroll());
        bevel(g, bx, ty, bx + SCROLL_W, ty + thumb, maxScroll() == 0 ? SLOT : PANEL);
    }

    private void renderGrid(GuiGraphicsExtractor g) {
        int x0 = leftPos + GRID_X, y0 = topPos + GRID_Y, size = Blueprint.SIZE * CELL;
        g.fill(x0 - 1, y0 - 1, x0 + size + 1, y0 + size + 1, SLOT_DARK);
        g.fill(x0, y0, x0 + size, y0 + size, PAPER);
        for (int i = 1; i < Blueprint.SIZE; i++) {     // blueprint paper
            g.fill(x0 + i * CELL, y0, x0 + i * CELL + 1, y0 + size, PAPER_LINE);
            g.fill(x0, y0 + i * CELL, x0 + size, y0 + i * CELL + 1, PAPER_LINE);
        }
        Blueprint b = menu.blueprint();
        if (b == null) {
            g.centeredText(font, "Pick a gun or part", x0 + size / 2, y0 + size / 2 - 8, 0xFFB8CCE4);
            g.centeredText(font, "from the list", x0 + size / 2, y0 + size / 2 + 4, 0xFFB8CCE4);
            return;
        }
        for (int cell = 0; cell < Blueprint.CELLS; cell++) {
            Ingredient want = b.ingredient(cell);
            if (want == null) continue;
            int x = x0 + (cell % Blueprint.SIZE) * CELL + 1, y = y0 + (cell / Blueprint.SIZE) * CELL + 1;
            ItemStack have = menu.cell(cell);
            boolean filled = !have.isEmpty();
            g.pose().pushMatrix();
            g.pose().translate(x, y);
            g.pose().scale(0.5f, 0.5f);
            g.item(filled ? have : shown(want), 0, 0);
            g.pose().popMatrix();
            if (!filled) g.fill(x, y, x + CELL - 1, y + CELL - 1, GHOST);
        }
    }

    /** The work: the picked item, the bar and what it says, the materials list. */
    private void renderJob(GuiGraphicsExtractor g) {
        Blueprint b = menu.blueprint();
        int x = leftPos + BAR_X, y = topPos + BAR_Y;
        g.fill(x, y, x + BAR_W, y + 8, SLOT_DARK);
        if (b == null) return;
        g.text(font, b.resultStack().getHoverName(), leftPos + 274, topPos + 18, TEXT, false);
        boolean complete = missing(b) == 0;
        float f = b.ticks() == 0 ? 0f : Math.min(1f, menu.progress() / (float) b.ticks());
        if (f > 0) g.fill(x + 1, y + 1, x + 1 + (int) ((BAR_W - 2) * f), y + 7, complete ? 0xFF5BC45B : 0xFFB0B05B);
        String state;
        boolean waiting = !menu.output().isEmpty() && menu.progress() == 0;
        if (waiting && complete && b.ticks() > 0) state = "Take the last one out";
        else if (waiting && !complete) state = "Done! Take it out";
        else if (!complete) state = missing(b) + " material" + (missing(b) == 1 ? "" : "s") + " missing";
        else if (b.ticks() == 0) state = "Ready";
        else state = String.format("Working %.1f / %d s", menu.progress() / 20f, b.ticks() / 20);
        g.text(font, state, x, y - 11, TEXT, false);
        int i = 0;
        for (Map.Entry<Character, Integer> e : b.counts().entrySet()) {
            Ingredient want = b.key().get(e.getKey());
            int need = e.getValue(), on = onTable(b, e.getKey()), bag = inInventory(want);
            int mx = leftPos + 274 + (i % 2) * 80, my = topPos + MAT_Y + (i / 2) * 10;
            g.pose().pushMatrix();
            g.pose().translate(mx, my);
            g.pose().scale(0.5f, 0.5f);
            g.item(shown(want), 0, 0);
            g.pose().popMatrix();
            int col = on >= need ? 0xFF2E7D2E : on + bag >= need ? 0xFF404040 : 0xFFB03030;
            g.text(font, on + "/" + need + (on < need && bag > 0 ? " (+" + Math.min(bag, need - on) + ")" : ""), mx + 10, my, col, false);
            i++;
        }
    }

    /** What a material is drawn as: its first item (any planks: oak). */
    private ItemStack shown(Ingredient want) {
        return shown.computeIfAbsent(want, w -> w.items().findFirst().map(h -> new ItemStack(h.value())).orElse(ItemStack.EMPTY));
    }

    /** A material's name: "Any plant" for a cell that takes any of several items, else its item's name. */
    private Component name(char letter, Ingredient want) {
        String label = GunsmithingRecipes.label(letter);
        return label != null ? Component.literal(label) : shown(want).getHoverName();
    }

    private int missing(Blueprint b) {
        int n = 0;
        for (int cell = 0; cell < Blueprint.CELLS; cell++) if (b.ingredient(cell) != null && menu.cell(cell).isEmpty()) n++;
        return n;
    }

    private int onTable(Blueprint b, char letter) {
        int n = 0;
        for (int cell = 0; cell < Blueprint.CELLS; cell++) if (b.letter(cell) == letter && !menu.cell(cell).isEmpty()) n++;
        return n;
    }

    private int inInventory(Ingredient want) {
        int n = 0;
        for (ItemStack st : minecraft.player.getInventory().getNonEquipmentItems()) if (!st.isEmpty() && want.test(st)) n += st.getCount();
        return n;
    }

    /** Called inside the scaled pose with window coordinates; the tooltips themselves need screen coordinates. */
    @Override
    protected void extractTooltip(GuiGraphicsExtractor g, int mx, int my) {
        if (!menu.getCarried().isEmpty()) return;
        int r = recipeAt(mx, my);
        if (r >= 0) {
            Blueprint b = GunsmithingRecipes.get(r);
            List<Component> tip = new ArrayList<>();
            tip.add(b.resultStack().getHoverName());
            String made = b.ticks() == 0 ? "Made at once" : "Takes " + b.ticks() / 20 + " s at the table";
            tip.add(Component.literal(b.count() > 1 ? made + ", " + b.count() + " at a time" : made).withStyle(ChatFormatting.GRAY));
            for (Map.Entry<Character, Integer> e : b.counts().entrySet())
                tip.add(Component.literal(e.getValue() + " x ").append(name(e.getKey(), b.key().get(e.getKey()))).withStyle(ChatFormatting.DARK_GRAY));
            tip.add(Component.literal(b.ammo() ? "Shift-click to craft all" : "Click to lay out your materials")
                    .withStyle(ChatFormatting.YELLOW));
            g.setTooltipForNextFrame(font, tip, Optional.empty(), ItemStack.EMPTY, real(mx), real(my));
            return;
        }
        Blueprint b = menu.blueprint();
        int cx = (int) Math.floor((mx - leftPos - GRID_X) / (double) CELL), cy = (int) Math.floor((my - topPos - GRID_Y) / (double) CELL);
        if (b != null && cx >= 0 && cy >= 0 && cx < Blueprint.SIZE && cy < Blueprint.SIZE && mx >= leftPos + GRID_X && my >= topPos + GRID_Y) {
            int cell = cy * Blueprint.SIZE + cx;
            Ingredient want = b.ingredient(cell);
            if (want == null) return;
            ItemStack have = menu.cell(cell);
            List<Component> tip = new ArrayList<>();
            tip.add(have.isEmpty() ? name(b.letter(cell), want) : have.getHoverName());
            if (have.isEmpty()) tip.add(Component.literal("Missing").withStyle(ChatFormatting.RED));
            g.setTooltipForNextFrame(font, tip, Optional.empty(), ItemStack.EMPTY, real(mx), real(my));
            return;
        }
        super.extractTooltip(g, real(mx), real(my)); // the hovered slot was found with window coordinates already
    }

    @Override
    protected void extractLabels(GuiGraphicsExtractor g, int mouseX, int mouseY) {
        g.text(font, title, 8, 6, TEXT, false);
        g.text(font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, TEXT, false);
    }

    // ---- vanilla-style panels ------------------------------------------------------------------

    private static void bevel(GuiGraphicsExtractor g, int x0, int y0, int x1, int y1, int fill) {
        g.fill(x0, y0, x1, y1, 0xFF000000);
        g.fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill);
        g.fill(x0 + 1, y0 + 1, x1 - 2, y0 + 3, LIGHT);
        g.fill(x0 + 1, y0 + 1, x0 + 3, y1 - 2, LIGHT);
        g.fill(x0 + 3, y1 - 3, x1 - 1, y1 - 1, DARK);
        g.fill(x1 - 3, y0 + 3, x1 - 1, y1 - 1, DARK);
    }

    /** An 18x18 slot well at (x, y). */
    private static void slot(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x, y, x + 18, y + 18, SLOT_DARK);
        g.fill(x + 1, y + 1, x + 18, y + 18, LIGHT);
        g.fill(x + 1, y + 1, x + 17, y + 17, SLOT);
    }
}
