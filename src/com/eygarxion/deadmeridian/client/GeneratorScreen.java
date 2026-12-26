package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.power.GeneratorMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

public class GeneratorScreen extends AbstractContainerScreen<GeneratorMenu> {
    private static final int BAR_X = 72;
    private static final int BAR_Y = 24;
    private static final int BAR_W = 92;
    private Button power;

    public GeneratorScreen(GeneratorMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
    }

    @Override
    protected void init() {
        super.init();
        power = Button.builder(label(), b -> minecraft.gameMode.handleInventoryButtonClick(menu.containerId, 0))
                .bounds(leftPos + BAR_X, topPos + 50, BAR_W, 20).build();
        addRenderableWidget(power);
    }

    private Component label() {
        return Component.translatable(menu.enabled() ? "gui.deadmeridian.generator.off" : "gui.deadmeridian.generator.on");
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        power.setMessage(label());
        super.render(graphics, mouseX, mouseY, partialTick);
        renderTooltip(graphics, mouseX, mouseY);
    }

    private static void slot(GuiGraphics g, int x, int y) {
        g.fill(x - 1, y - 1, x + 17, y + 17, 0xFF373737);
        g.fill(x, y, x + 17, y + 17, 0xFFFFFFFF);
        g.fill(x, y, x + 16, y + 16, 0xFF8B8B8B);
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        g.fill(x, y, x + imageWidth, y + imageHeight, 0xFF555555);
        g.fill(x + 1, y + 1, x + imageWidth - 1, y + imageHeight - 1, 0xFFC6C6C6);
        slot(g, x + GeneratorMenu.FUEL_X, y + GeneratorMenu.FUEL_Y);
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                slot(g, x + 8 + col * 18, y + 84 + row * 18);
            }
        }
        for (int col = 0; col < 9; col++) {
            slot(g, x + 8 + col * 18, y + 142);
        }
        int lamp = menu.running() ? 0xFF4CD94C : menu.enabled() ? 0xFFE0A030 : 0xFF7A2020;
        g.fill(x + 22, y + 39, x + 34, y + 49, 0xFF202020);
        g.fill(x + 23, y + 40, x + 33, y + 48, lamp);
        g.fill(x + BAR_X - 1, y + BAR_Y - 1, x + BAR_X + BAR_W + 1, y + BAR_Y + 11, 0xFF373737);
        g.fill(x + BAR_X, y + BAR_Y, x + BAR_X + BAR_W, y + BAR_Y + 10, 0xFF2A2A2A);
        if (menu.burnMax() > 0 && menu.burn() > 0) {
            int w = Math.max(1, BAR_W * menu.burn() / menu.burnMax());
            g.fill(x + BAR_X, y + BAR_Y, x + BAR_X + w, y + BAR_Y + 10, 0xFFE8B020);
        }
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        g.drawString(font, title, titleLabelX, titleLabelY, 0x404040, false);
        g.drawString(font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, 0x404040, false);
        int left = menu.burn();
        String clock = left >= 3600 ? String.format("%d:%02d:%02d", left / 3600, left / 60 % 60, left % 60)
                : String.format("%d:%02d", left / 60, left % 60);
        Component state = Component.translatable(menu.running() ? "gui.deadmeridian.generator.running"
                : menu.enabled() ? "gui.deadmeridian.generator.no_fuel" : "gui.deadmeridian.generator.stopped");
        g.drawString(font, state, BAR_X, 13, 0x404040, false);
        g.drawString(font, clock, BAR_X, BAR_Y + 14, 0x404040, false);
        g.drawString(font, Component.translatable("gui.deadmeridian.generator.fuel"), 14, 26, 0x404040, false);
    }
}
