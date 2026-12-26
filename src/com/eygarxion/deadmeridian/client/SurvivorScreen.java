package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.entity.Survivor;
import com.eygarxion.deadmeridian.network.SurvivorCommand;
import com.eygarxion.deadmeridian.network.SurvivorView;
import com.eygarxion.deadmeridian.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.network.PacketDistributor;

public class SurvivorScreen extends Screen {
    private static final int PANEL_W = 300;
    private static final int PANEL_H = 190;
    private final int entity;
    private SurvivorView view;
    private Button gift;
    private Button keepsake;
    private Button propose;

    private SurvivorScreen(SurvivorView view) {
        super(Component.literal(view.name()));
        this.entity = view.entity();
        this.view = view;
    }

    public static void show(SurvivorView view) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.screen instanceof AbstractContainerScreen<?>) {
            return;
        }
        if (minecraft.screen instanceof SurvivorScreen screen && screen.entity == view.entity()) {
            screen.view = view;
            screen.rebuildWidgets();
        } else {
            minecraft.setScreen(new SurvivorScreen(view));
        }
    }

    private int left() {
        return (width - PANEL_W) / 2;
    }

    private int top() {
        return (height - PANEL_H) / 2;
    }

    @Override
    protected void init() {
        int x = left() + 112;
        int y = top() + 70;
        int w = 88;
        int tier = view.tier();
        propose = null;
        int flags = view.mode() >> 2;
        int mode = view.mode() & 3;
        boolean child = (flags & Survivor.FLAG_CHILD) != 0;
        boolean adult = !child;
        Button greet = add(x, y, w, "greet", Survivor.ACT_GREET, true);
        fit(greet, add(x + w + 4, y, w, "chat", Survivor.ACT_CHAT, true));
        Button second = adult ? add(x, y + 22, w, "flirt", Survivor.ACT_FLIRT, (flags & Survivor.FLAG_ROMANCE) != 0)
                : add(x, y + 22, w, "play", Survivor.ACT_PLAY, true);
        gift = add(x + w + 4, y + 22, w, "gift", Survivor.ACT_GIFT, true);
        fit(second, gift);
        boolean following = mode == Survivor.Mode.FOLLOW.ordinal();
        boolean staying = mode == Survivor.Mode.STAY.ordinal();
        Button order = add(x, y + 44, w, following ? "stay" : "follow", following ? Survivor.ACT_STAY : Survivor.ACT_FOLLOW, true);
        fit(order, add(x + w + 4, y + 44, w, "wander", Survivor.ACT_WANDER, following || staying));
        Button inventory = add(x, y + 66, w, "inventory", Survivor.ACT_INVENTORY, adult && (flags & Survivor.FLAG_SPOUSE) != 0);
        fit(inventory, addRenderableWidget(Button.builder(Component.translatable("gui.deadmeridian.survivor.close"), b -> onClose())
                .bounds(x + w + 4, y + 66, w, 20).build()));
        keepsake = null;
        Button last = adult ? add(x, y + 88, w, "trade", Survivor.ACT_TRADE, true) : add(x, y + 88, w, "hug", Survivor.ACT_HUG, true);
        if (!adult && (flags & Survivor.FLAG_KEEPSAKE) == 0) {
            keepsake = add(x + w + 4, y + 88, w, "keepsake", Survivor.ACT_KEEPSAKE, true);
            fit(last, keepsake);
        }
        if ((flags & Survivor.FLAG_SPOUSE) != 0) {
            fit(last, add(x + w + 4, y + 88, w, (flags & Survivor.FLAG_EXPECTING) != 0 ? "expecting" : "baby", Survivor.ACT_BABY,
                    (flags & Survivor.FLAG_EXPECTING) == 0));
        } else if ((flags & Survivor.FLAG_ROMANCE) != 0 && tier >= 4) {
            propose = add(x + w + 4, y + 88, w, "propose", Survivor.ACT_PROPOSE, true);
            fit(last, propose);
        }
    }

    private void fit(Button left, Button right) {
        int[] widths = ButtonRow.widths(left.getWidth() + 4 + right.getWidth(), 4, font.width(left.getMessage()), font.width(right.getMessage()));
        left.setWidth(widths[0]);
        right.setX(left.getX() + widths[0] + 4);
        right.setWidth(widths[1]);
    }

    private Button add(int x, int y, int w, String key, int action, boolean active) {
        Button button = Button.builder(Component.translatable("gui.deadmeridian.survivor." + key),
                b -> PacketDistributor.sendToServer(new SurvivorCommand(entity, (byte) action))).bounds(x, y, w, 20).build();
        button.active = active;
        return addRenderableWidget(button);
    }

    @Override
    public void tick() {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null || minecraft.level == null || !(minecraft.level.getEntity(entity) instanceof Survivor survivor)
                || !survivor.isAlive() || survivor.distanceToSqr(minecraft.player) > 64.0) {
            onClose();
            return;
        }
        if (gift != null) {
            gift.active = !minecraft.player.getMainHandItem().isEmpty();
        }
        if (keepsake != null) {
            keepsake.active = !minecraft.player.getMainHandItem().isEmpty();
        }
        if (propose != null) {
            propose.active = minecraft.player.getMainHandItem().is(ModItems.ENGAGEMENT_RING.get());
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        for (var child : children()) {
            if (child instanceof Button button) {
                int bx = button.getX();
                int by = button.getY();
                if (!button.active) {
                    graphics.fill(bx, by, bx + button.getWidth(), by + button.getHeight(), 0x78141210);
                } else if (button.isHoveredOrFocused()) {
                    graphics.renderOutline(bx, by, button.getWidth(), button.getHeight(), 0xFFFFD890);
                }
            }
        }
    }

    @Override
    public void renderBackground(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(graphics, mouseX, mouseY, partialTick);
        int x = left();
        int y = top();
        graphics.fill(x, y, x + PANEL_W, y + PANEL_H, 0xD8141210);
        graphics.renderOutline(x, y, PANEL_W, PANEL_H, 0xFF6E5A3A);
        graphics.fill(x + 6, y + 6, x + 104, y + PANEL_H - 6, 0x80000000);
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level != null && minecraft.level.getEntity(entity) instanceof Survivor survivor) {
            InventoryScreen.renderEntityInInventoryFollowsMouse(graphics, x + 8, y + 10, x + 102, y + PANEL_H - 10, 58, 0.0625F, mouseX, mouseY,
                    survivor);
        }
        graphics.drawString(font, title, x + 112, y + 10, 0xFFF0E6D0, true);
        boolean married = ((view.mode() >> 2) & Survivor.FLAG_SPOUSE) != 0;
        boolean childView = ((view.mode() >> 2) & Survivor.FLAG_CHILD) != 0;
        Component tierName = Component.translatable(childView ? "gui.deadmeridian.survivor.tier.child." + view.tier()
                : married ? "gui.deadmeridian.survivor.tier.spouse" : "gui.deadmeridian.survivor.tier." + view.tier());
        graphics.drawString(font, tierName, x + PANEL_W - 10 - font.width(tierName), y + 10, tierColor(view.tier()), true);
        Component mood = Component.translatable("gui.deadmeridian.survivor.personality." + ((view.mode() >> 2) >> Survivor.PERSONALITY_SHIFT & 3));
        graphics.drawString(font, mood, x + 112, y + 21, 0xFF9A8F7A, false);
        int barX = x + 112;
        int barY = y + 33;
        int barW = PANEL_W - 122;
        graphics.fill(barX, barY, barX + barW, barY + 6, 0xFF2A2420);
        float fill = Mth.clamp(view.trust() / (float) Survivor.MAX_TRUST, 0.0F, 1.0F);
        graphics.fill(barX, barY, barX + (int) (barW * fill), barY + 6, 0xFF000000 | tierColor(view.tier()));
        for (int i = 1; i < Survivor.TIERS.length; i++) {
            int tx = barX + (int) (barW * Survivor.TIERS[i] / (float) Survivor.MAX_TRUST);
            graphics.fill(tx, barY - 1, tx + 1, barY + 7, 0xFF8A7A60);
        }
        if (!view.line().isEmpty()) {
            Component line = Component.literal("“").append(Component.translatable(view.line().contains(".") ? view.line()
                    : "survivor.line." + view.line())).append("”");
            graphics.drawWordWrap(font, line, x + 112, y + 43, PANEL_W - 122, 0xFFD8CCB0);
        }
    }

    private static int tierColor(int tier) {
        return switch (tier) {
            case 1 -> 0xC8B070;
            case 2 -> 0x8CC060;
            case 3 -> 0xE08A50;
            case 4 -> 0xE0506A;
            default -> 0x9A9A9A;
        };
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        super.removed();
        PacketDistributor.sendToServer(new SurvivorCommand(entity, (byte) Survivor.ACT_CLOSE));
    }
}
