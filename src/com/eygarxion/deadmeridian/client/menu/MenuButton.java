package com.eygarxion.deadmeridian.client.menu;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

public class MenuButton extends Button {
    private static final ResourceLocation NORMAL = DeadMeridian.id("menu/button");
    private static final ResourceLocation HOVER = DeadMeridian.id("menu/button_highlighted");
    private static final ResourceLocation DISABLED = DeadMeridian.id("menu/button_disabled");

    private final int seed;
    private float glow;

    public MenuButton(Button source, Component label) {
        super(source.getX(), source.getY(), source.getWidth(), source.getHeight(), label, button -> source.onPress(), DEFAULT_NARRATION);
        this.active = source.active;
        this.visible = source.visible;
        this.setTooltip(source.getTooltip());
        this.seed = source.getX() * 31 + source.getY() * 17;
    }

    @Override
    protected void renderWidget(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        boolean lit = this.active && this.isHoveredOrFocused();
        this.glow = Mth.lerp(0.25F, this.glow, lit ? 1.0F : 0.0F);
        RenderSystem.enableBlend();
        RenderSystem.enableDepthTest();
        graphics.setColor(1.0F, 1.0F, 1.0F, this.alpha);
        graphics.blitSprite(!this.active ? DISABLED : lit ? HOVER : NORMAL, this.getX(), this.getY(), this.getWidth(), this.getHeight());
        if (this.glow > 0.02F) {
            int a = (int) (this.glow * this.alpha * 70) << 24;
            graphics.fillGradient(this.getX() + 2, this.getY() + 2, this.getX() + this.getWidth() - 2, this.getY() + this.getHeight() - 2,
                    a | 0x6E0A0A, 0x00000000);
        }
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        Font font = minecraft.font;
        long time = Util.getMillis() / 90L;
        int jitter = lit && ((time + this.seed) % 23 == 0) ? 1 : 0;
        int base = !this.active ? 0x6A6A6A : lit ? 0xF2D7C9 : 0xC9C2B8;
        int color = base | Mth.ceil(this.alpha * 255.0F) << 24;
        int text = font.width(this.getMessage());
        int x = this.getX() + (this.getWidth() - text) / 2 + jitter;
        int y = this.getY() + (this.getHeight() - 8) / 2;
        if (this.glow > 0.05F) {
            int marker = Mth.ceil(this.alpha * this.glow * 255.0F) << 24 | 0xB01818;
            graphics.drawString(font, "▸", x - 9 - Math.round((1.0F - this.glow) * 4), y, marker, false);
        }
        graphics.drawString(font, this.getMessage(), x, y, color, true);
    }
}
