package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.network.KitChoice;
import com.eygarxion.deadmeridian.world.StarterKits;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

public class KitScreen extends Screen {
    private final List<List<ItemStack>> kits = new ArrayList<>();
    private KitLayout layout;
    private int scroll;
    private int hovered = -1;
    private boolean scrolling;

    private KitScreen() {
        super(Component.translatable("gui.deadmeridian.kit.title"));
    }

    public static void show() {
        Minecraft.getInstance().setScreen(new KitScreen());
    }

    @Override
    protected void init() {
        kits.clear();
        int items = 1;
        for (int i = 0; i < StarterKits.NAMES.length; i++) {
            kits.add(StarterKits.contents(minecraft.level, i));
            items = Math.max(items, kits.get(i).size());
        }
        layout = KitLayout.of(width, height, 28 + hint().size() * 10, kits.size(), items, this::textLines);
        scroll = Mth.clamp(scroll, 0, layout.maxScroll());
    }

    private List<FormattedCharSequence> hint() {
        return font.split(Component.translatable("gui.deadmeridian.kit.hint"), width - 16);
    }

    private List<FormattedCharSequence> description(int kit, int textWidth) {
        return font.split(Component.translatable("gui.deadmeridian.kit." + StarterKits.NAMES[kit] + ".desc"), textWidth);
    }

    private int textLines(int textWidth) {
        int lines = 0;
        for (int i = 0; i < kits.size(); i++) {
            lines = Math.max(lines, description(i, textWidth).size());
        }
        return lines;
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        List<FormattedCharSequence> hint = hint();
        int head = layout.top() - 20 - hint.size() * 10;
        graphics.drawCenteredString(font, title, width / 2, head, 0xFFF0E6D0);
        for (int l = 0; l < hint.size(); l++) {
            graphics.drawCenteredString(font, hint.get(l), width / 2, head + 13 + l * 10, 0xFFA89C88);
        }
        hovered = -1;
        ItemStack tip = ItemStack.EMPTY;
        boolean inView = mouseY >= layout.viewTop() && mouseY < layout.viewBottom() && !scrolling;
        int cardW = layout.cardW();
        int cardH = layout.cardH();
        graphics.enableScissor(0, layout.viewTop(), width, layout.viewBottom());
        for (int i = 0; i < kits.size(); i++) {
            int x = layout.cardX(i);
            int y = layout.cardY(i) - scroll;
            boolean over = inView && mouseX >= x && mouseX < x + cardW && mouseY >= y && mouseY < y + cardH;
            if (over) {
                hovered = i;
            }
            graphics.fill(x, y, x + cardW, y + cardH, over ? 0xE0262018 : 0xD8141210);
            graphics.renderOutline(x, y, cardW, cardH, over ? 0xFFD8B070 : 0xFF6E5A3A);
            graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.kit." + StarterKits.NAMES[i]), x + cardW / 2, y + 8,
                    over ? 0xFFFFE0A0 : 0xFFF0E6D0);
            List<FormattedCharSequence> lines = description(i, cardW - 12);
            for (int l = 0; l < lines.size(); l++) {
                graphics.drawString(font, lines.get(l), x + 6, y + 22 + l * 10, 0xFFA89C88, false);
            }
            List<ItemStack> items = kits.get(i);
            for (int s = 0; s < items.size(); s++) {
                int sx = x + layout.slotX(items.size(), s);
                int sy = y + layout.slotY(s);
                graphics.fill(sx - 1, sy - 1, sx + 19, sy + 19, 0xFF2A2420);
                graphics.renderOutline(sx - 2, sy - 2, 22, 22, 0xFF4A3E2C);
                ItemStack stack = items.get(s);
                graphics.renderItem(stack, sx + 1, sy + 1);
                graphics.renderItemDecorations(font, stack, sx + 1, sy + 1);
                if (over && mouseX >= sx - 1 && mouseX < sx + 19 && mouseY >= sy - 1 && mouseY < sy + 19) {
                    tip = stack;
                }
            }
            if (over) {
                graphics.drawCenteredString(font, Component.translatable("gui.deadmeridian.kit.pick"), x + cardW / 2, y + cardH - 14, 0xFFD8B070);
            }
        }
        graphics.disableScissor();
        if (layout.maxScroll() > 0) {
            int track = layout.viewBottom() - layout.viewTop();
            int bar = Math.max(16, track * track / (track + layout.maxScroll()));
            int y = layout.viewTop() + (track - bar) * scroll / layout.maxScroll();
            graphics.fill(barX(), layout.viewTop(), barX() + 4, layout.viewBottom(), 0xFF141210);
            graphics.fill(barX(), y, barX() + 4, y + bar, scrolling ? 0xFFD8B070 : 0xFF8A7A60);
        }
        if (!tip.isEmpty()) {
            graphics.renderTooltip(font, tip, mouseX, mouseY);
        }
    }

    private int barX() {
        return layout.right() + 2;
    }

    private void scrollTo(double value) {
        scroll = Mth.clamp((int) Math.round(value), 0, layout.maxScroll());
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && layout.maxScroll() > 0 && mouseX >= barX() - 1 && mouseX < barX() + 6 && mouseY >= layout.viewTop()) {
            scrolling = true;
            return mouseDragged(mouseX, mouseY, button, 0.0, 0.0);
        }
        if (button == 0 && hovered >= 0) {
            PacketDistributor.sendToServer(new KitChoice((byte) hovered));
            onClose();
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double dx, double dy) {
        if (scrolling) {
            double track = layout.viewBottom() - layout.viewTop();
            double bar = Math.max(16.0, track * track / (track + layout.maxScroll()));
            scrollTo((mouseY - layout.viewTop() - bar / 2.0) / (track - bar) * layout.maxScroll());
            return true;
        }
        return super.mouseDragged(mouseX, mouseY, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        scrolling = false;
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double dx, double dy) {
        scrollTo(scroll - dy * 20.0);
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if (layout.maxScroll() > 0 && (key == GLFW.GLFW_KEY_DOWN || key == GLFW.GLFW_KEY_UP)) {
            scrollTo(scroll + (key == GLFW.GLFW_KEY_DOWN ? 20 : -20));
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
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
