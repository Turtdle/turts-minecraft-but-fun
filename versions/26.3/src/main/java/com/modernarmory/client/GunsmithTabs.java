package com.modernarmory.client;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/** The two tabs over both Gunsmith Table screens: Craft and Attachments. */
final class GunsmithTabs {
    static final int CRAFT = 0, ATTACHMENTS = 1;
    static final int H = 14, W = 72, GAP = 2, X0 = 4;
    private static final String[] LABELS = {"Craft", "Attachments"};

    /** Draws the tabs on top of a window whose top-left is ({@code left}, {@code top}); {@code active} is lit. */
    static void render(GuiGraphicsExtractor g, Font font, int left, int top, int active, int mouseX, int mouseY) {
        for (int i = 0; i < LABELS.length; i++) {
            int x0 = left + X0 + i * (W + GAP), x1 = x0 + W, y0 = top - H, y1 = top + (i == active ? 1 : 0);
            boolean on = i == active, hover = !on && at(left, top, mouseX, mouseY) == i;
            g.fill(x0, y0, x1, y1, 0xFF000000);
            g.fill(x0 + 1, y0 + 1, x1 - 1, y1, on ? 0xFFC6C6C6 : hover ? 0xFFA8A8A8 : 0xFF8B8B8B);
            g.fill(x0 + 1, y0 + 1, x1 - 1, y0 + 2, 0xFFFFFFFF);
            g.fill(x0 + 1, y0 + 1, x0 + 2, y1, 0xFFFFFFFF);
            g.text(font, LABELS[i], (x0 + x1 - font.width(LABELS[i])) / 2, y0 + 4, on ? 0xFF404040 : 0xFFF0F0F0, !on);
        }
    }

    /** The tab under the mouse, or -1. */
    static int at(int left, int top, double mouseX, double mouseY) {
        if (mouseY < top - H || mouseY >= top) return -1;
        for (int i = 0; i < LABELS.length; i++) {
            int x0 = left + X0 + i * (W + GAP);
            if (mouseX >= x0 && mouseX < x0 + W) return i;
        }
        return -1;
    }

    private GunsmithTabs() {}
}
