package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.network.KitChoice;
import com.eygarxion.deadmeridian.world.StarterKits;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.ArrayList;
import java.util.List;


public class KitScreen extends Screen {
    private static final int CARD_W = 112;
    private static final int CARD_H = 132;
    private static final int GAP = 8;

    private final List<List<ItemStack>> kits = new ArrayList<>();
    private int columns;
    private int top;
    private int hovered = -1;

    private KitScreen() {
        super(Component.translatable("gui.deadmeridian.kit.title"));
    }

    public static void show() {
        Minecraft.getInstance().setScreen(new KitScreen());
    }

    @Override
    protected void init() {
        kits.clear();
        for (int i = 0; i < StarterKits.NAMES.length; i++) {
            kits.add(StarterKits.contents(minecraft.level, i));
        }
        columns = Math.max(1, Math.min(kits.size(), (width - 16 + GAP) / (CARD_W + GAP)));
        int rows = (kits.size() + columns - 1) / columns;
        top = Math.max(42, (height - rows * (CARD_H + GAP) + GAP) / 2 + 12);
    }

    private int cardX(int index) {
        int row = index / columns;
        int inRow = Math.min(columns, kits.size() - row * columns);
        int rowLeft = (width - inRow * (CARD_W + GAP) + GAP) / 2;
        return rowLeft + (index % columns) * (CARD_W + GAP);
    }

    private int cardY(int index) {
        return top + (index / columns) * (CARD_H + GAP);
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, top - 30, 0xFFF0E6D0);
        graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.kit.hint"), width / 2, top - 17, 0xFFA89C88);
        hovered = -1;
        ItemStack tip = ItemStack.EMPTY;
        for (int i = 0; i < kits.size(); i++) {
            int x = cardX(i);
            int y = cardY(i);
            boolean over = mouseX >= x && mouseX < x + CARD_W && mouseY >= y && mouseY < y + CARD_H;
            if (over) {
                hovered = i;
            }
            graphics.fill(x, y, x + CARD_W, y + CARD_H, over ? 0xE0262018 : 0xD8141210);
            graphics.renderOutline(x, y, CARD_W, CARD_H, over ? 0xFFD8B070 : 0xFF6E5A3A);
            String name = StarterKits.NAMES[i];
            graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.kit." + name), x + CARD_W / 2, y + 8, over ? 0xFFFFE0A0 : 0xFFF0E6D0);
            List<FormattedCharSequence> lines = font.split(Component.translatable("gui.deadmeridian.kit." + name + ".desc"), CARD_W - 12);
            for (int l = 0; l < Math.min(4, lines.size()); l++) {
                graphics.drawString(font, lines.get(l), x + 6, y + 22 + l * 10, 0xFFA89C88, false);
            }
            List<ItemStack> items = kits.get(i);
            int slotsX = x + (CARD_W - Math.min(4, items.size()) * 24 + 4) / 2;
            for (int s = 0; s < items.size(); s++) {
                int sx = slotsX + (s % 4) * 24;
                int sy = y + 70 + (s / 4) * 24;
                graphics.fill(sx - 1, sy - 1, sx + 19, sy + 19, 0xFF2A2420);
                graphics.renderOutline(sx - 2, sy - 2, 22, 22, 0xFF4A3E2C);
                ItemStack stack = items.get(s);
                graphics.renderItem(stack, sx + 1, sy + 1);
                graphics.renderItemDecorations(font, stack, sx + 1, sy + 1);
                if (mouseX >= sx - 1 && mouseX < sx + 19 && mouseY >= sy - 1 && mouseY < sy + 19) {
                    tip = stack;
                }
            }
            if (over) {
                graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.kit.pick"), x + CARD_W / 2, y + CARD_H - 14, 0xFFD8B070);
            }
        }
        if (!tip.isEmpty()) {
            graphics.renderTooltip(font, tip, mouseX, mouseY);
        }
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && hovered >= 0) {
            PacketDistributor.sendToServer(new KitChoice((byte) hovered));
            onClose();
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return false;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
