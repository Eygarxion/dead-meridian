package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.attach.AttachMenu;
import com.eygarxion.deadmeridian.attach.AttachRegistry;
import com.eygarxion.deadmeridian.attach.Attachment;
import com.eygarxion.deadmeridian.attach.Attachments;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.Locale;

public class AttachScreen extends AbstractContainerScreen<AttachMenu> {
    private static final int W = 176;
    private static final int H = 198;
    private static final int PANEL = 0xFF1C1B17;
    private static final int BORDER = 0xFF5F5A44;
    private static final int TEXT = 0xFFE0D4B0;
    private static final int MUTED = 0xFF8A8270;
    private static final int GOLD = 0xFFE3C35A;
    private static final int AQUA = 0xFF7FC8D8;
    private static final int BAD = 0xFFD8574A;
    private static final int GOOD = 0xFF8FCF6A;

    private Button attach;
    private Button confirm;
    private Button cancel;
    private boolean asking;

    public AttachScreen(AttachMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        imageWidth = W;
        imageHeight = H;
        inventoryLabelX = AttachMenu.INVENTORY_X;
        inventoryLabelY = AttachMenu.INVENTORY_Y - 11;
        titleLabelX = 8;
        titleLabelY = 7;
    }

    @Override
    protected void init() {
        super.init();
        attach = addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.attach.button"), b -> asking = true)
                .bounds(leftPos + 8, topPos + 88, 160, 14).build());
        confirm = addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.attach.confirm"), b -> {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, AttachMenu.CONFIRM);
            asking = false;
        }).bounds(leftPos + 8, topPos + 88, 78, 14).build());
        cancel = addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.attach.cancel"), b -> asking = false)
                .bounds(leftPos + 90, topPos + 88, 78, 14).build());
    }

    @Override
    protected void containerTick() {
        super.containerTick();
        boolean ready = menu.check() == AttachMenu.Problem.NONE;
        if (!ready) {
            asking = false;
        }
        attach.visible = !asking;
        attach.active = ready;
        confirm.visible = asking;
        cancel.visible = asking;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        super.render(g, mouseX, mouseY, partial);
        renderTooltip(g, mouseX, mouseY);
        for (int i = 0; i < 2; i++) {
            if (overTab(mouseX, mouseY, i)) {
                g.renderTooltip(font, Component.translatable(i == 0 ? "gui.deadmeridian.workbench.crafting" : "gui.deadmeridian.workbench.attach"),
                        mouseX, mouseY);
            }
        }
    }

    @Override
    protected void renderBg(GuiGraphics g, float partial, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        tab(g, x + W - 2, y + 12, false, new ItemStack(Items.CRAFTING_TABLE));
        tab(g, x + W - 2, y + 38, true, new ItemStack(Items.SMITHING_TABLE));
        g.fill(x, y, x + W, y + H, 0xFF0C0C0A);
        g.fill(x + 1, y + 1, x + W - 1, y + H - 1, PANEL);
        g.renderOutline(x, y, W, H, BORDER);
        g.fill(x + 4, y + 18, x + W - 4, y + 84, 0xFF141410);
        g.renderOutline(x + 4, y + 18, W - 8, 66, 0xFF3F3B2F);
        for (Slot slot : menu.slots) {
            g.fill(x + slot.x - 1, y + slot.y - 1, x + slot.x + 17, y + slot.y + 17, 0xFF0C0C0A);
            g.renderOutline(x + slot.x - 1, y + slot.y - 1, 18, 18, 0xFF3F3B2F);
        }
        g.renderOutline(x + AttachMenu.TARGET_X - 3, y + AttachMenu.TARGET_Y - 3, 22, 22, GOLD);
        ItemStack target = menu.target();
        Attachments data = Attachments.of(target);
        ghost(g, target, data.effectAttachment(), x + AttachMenu.EFFECT_X, y + AttachMenu.EFFECT_Y);
        ghost(g, target, data.upgradeAttachment(), x + AttachMenu.UPGRADE_X, y + AttachMenu.UPGRADE_Y);
        g.fill(x + AttachMenu.TARGET_X + 17, y + AttachMenu.TARGET_Y + 8, x + AttachMenu.EFFECT_X - 2, y + AttachMenu.TARGET_Y + 9, 0xFF3F3B2F);
    }

    private void tab(GuiGraphics g, int tx, int ty, boolean on, ItemStack icon) {
        g.fill(tx, ty, tx + 24, ty + 24, on ? 0xFF2A2820 : 0xFF141410);
        g.renderOutline(tx, ty, 24, 24, on ? GOLD : BORDER);
        g.renderItem(icon, tx + 4, ty + 4);
    }

    private boolean overTab(double mouseX, double mouseY, int index) {
        int tx = leftPos + W - 2;
        int ty = topPos + 12 + index * 26;
        return mouseX >= tx && mouseX < tx + 24 && mouseY >= ty && mouseY < ty + 24;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && overTab(mouseX, mouseY, 0)) {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, AttachMenu.CRAFTING);
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    private void ghost(GuiGraphics g, ItemStack target, Attachment bound, int sx, int sy) {
        if (target.isEmpty() || bound == null) {
            return;
        }
        g.renderFakeItem(new ItemStack(AttachRegistry.ITEM_MAP.get(bound).get()), sx, sy);
        g.fill(sx, sy, sx + 16, sy + 16, 0x88101010);
        g.fill(sx + 11, sy + 10, sx + 16, sy + 16, 0xFF0C0C0A);
        g.fill(sx + 12, sy + 12, sx + 15, sy + 15, GOLD);
        g.renderOutline(sx + 12, sy + 9, 3, 4, GOLD);
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        g.drawString(font, title, titleLabelX, titleLabelY, TEXT, false);
        g.drawString(font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, MUTED, false);
        small(g, Component.translatable("gui.deadmeridian.attach.gear"), 12, 34, MUTED);
        ItemStack target = menu.target();
        Attachments data = Attachments.of(target);
        slotLabel(g, true, data, AttachMenu.EFFECT_X + 21, AttachMenu.EFFECT_Y + 1, GOLD);
        slotLabel(g, false, data, AttachMenu.UPGRADE_X + 21, AttachMenu.UPGRADE_Y + 1, AQUA);
        Component status;
        int color;
        if (asking) {
            status = Component.translatable("gui.deadmeridian.attach.warning");
            color = BAD;
        } else {
            AttachMenu.Problem problem = menu.check();
            status = Component.translatable("gui.deadmeridian.attach.problem." + problem.name().toLowerCase(Locale.ROOT));
            color = problem == AttachMenu.Problem.NONE ? GOOD
                    : problem == AttachMenu.Problem.NO_TARGET || problem == AttachMenu.Problem.NOTHING ? MUTED : BAD;
        }
        small(g, status, 8, 76, color);
    }

    private void slotLabel(GuiGraphics g, boolean effect, Attachments data, int x, int y, int color) {
        small(g, Component.translatable(effect ? "gui.deadmeridian.attach.effect" : "gui.deadmeridian.attach.upgrade"), x, y, color);
        Attachment bound = effect ? data.effectAttachment() : data.upgradeAttachment();
        Component state = bound == null
                ? Component.translatable("gui.deadmeridian.attach.empty")
                : Component.translatable("item.deadmeridian." + bound.id());
        small(g, state, x, y + 8, bound == null ? MUTED : TEXT);
    }

    private void small(GuiGraphics g, Component text, int x, int y, int color) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(0.75F, 0.75F, 1.0F);
        g.drawString(font, font.plainSubstrByWidth(text.getString(), 210), 0, 0, color, false);
        g.pose().popPose();
    }
}
