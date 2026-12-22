package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;


public class NightVisionView implements LayeredDraw.Layer {
    private static final ResourceLocation WHITE = DeadMeridian.id("textures/misc/white.png");
    private static final ResourceLocation VIGNETTE = DeadMeridian.id("textures/misc/nightvision_vignette.png");
    private static final ResourceLocation GRAIN = DeadMeridian.id("textures/misc/nightvision_grain.png");
    private final RandomSource random = RandomSource.create();

    @Override
    public void render(GuiGraphics graphics, DeltaTracker deltaTracker) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.options.hideGui || !minecraft.options.getCameraType().isFirstPerson() || !AccessoryClient.gogglesDown(minecraft.player)) {
            return;
        }
        int width = graphics.guiWidth();
        int height = graphics.guiHeight();
        RenderSystem.enableBlend();
        RenderSystem.depthMask(false);
        RenderSystem.blendFunc(GlStateManager.SourceFactor.DST_COLOR, GlStateManager.DestFactor.ZERO);
        graphics.setColor(0.42F, 1.0F, 0.5F, 1.0F);
        graphics.blit(WHITE, 0, 0, 0, 0.0F, 0.0F, width, height, 16, 16);
        RenderSystem.blendFunc(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE);
        graphics.setColor(0.02F, 0.07F, 0.03F, 1.0F);
        graphics.blit(WHITE, 0, 0, 0, 0.0F, 0.0F, width, height, 16, 16);
        RenderSystem.defaultBlendFunc();
        graphics.setColor(0.55F, 1.0F, 0.6F, 0.16F);
        graphics.blit(GRAIN, 0, 0, 0, random.nextInt(256), random.nextInt(256), width, height, 512, 512);
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        graphics.blit(VIGNETTE, 0, 0, 0, 0.0F, 0.0F, width, height, width, height);
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
    }
}
