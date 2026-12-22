package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.accessory.AccessoryMenu;
import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.ImageButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;


public class AccessoryScreen extends AbstractContainerScreen<AccessoryMenu> {
    private static final ResourceLocation BACKGROUND = DeadMeridian.id("textures/gui/accessories.png");
    private static final ResourceLocation PANEL = DeadMeridian.id("textures/gui/accessory_panel.png");
    private float mouseX;
    private float mouseY;

    public AccessoryScreen(AccessoryMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        titleLabelX = 97;
    }

    @Override
    protected void init() {
        super.init();
        ImageButton back = new ImageButton(leftPos + 63, topPos + 9, 11, 11, AccessoryControls.SPRITES, b -> {
            minecraft.player.closeContainer();
            minecraft.setScreen(new InventoryScreen(minecraft.player));
        });
        back.setTooltip(Tooltip.create(Component.translatable("container.inventory")));
        addRenderableWidget(back);
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        this.mouseX = mouseX;
        this.mouseY = mouseY;
        super.render(graphics, mouseX, mouseY, partialTick);
        renderTooltip(graphics, mouseX, mouseY);
    }

    @Override
    protected void renderBg(GuiGraphics graphics, float partialTick, int mouseX, int mouseY) {
        graphics.blit(BACKGROUND, leftPos, topPos, 0, 0, imageWidth, imageHeight);
        graphics.blit(PANEL, leftPos + AccessoryMenu.PANEL_X, topPos, 0, 0, 26, 12 + AccessorySlots.SIZE * 18, 32, 128);
        InventoryScreen.renderEntityInInventoryFollowsMouse(graphics, leftPos + 26, topPos + 8, leftPos + 75, topPos + 78, 30, 0.0625F, this.mouseX, this.mouseY,
                minecraft.player);
    }

    @Override
    protected void renderLabels(GuiGraphics graphics, int mouseX, int mouseY) {
        graphics.drawString(font, title, titleLabelX, titleLabelY, 0x404040, false);
    }

    @Override
    protected boolean hasClickedOutside(double mouseX, double mouseY, int left, int top, int button) {
        boolean panel = mouseX >= left + AccessoryMenu.PANEL_X && mouseX < left && mouseY >= top && mouseY < top + 12 + AccessorySlots.SIZE * 18;
        return !panel && super.hasClickedOutside(mouseX, mouseY, left, top, button);
    }
}
