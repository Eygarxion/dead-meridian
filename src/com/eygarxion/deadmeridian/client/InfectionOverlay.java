package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.effect.InfectionEffect;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;


public class InfectionOverlay implements LayeredDraw.Layer {
    private static final ResourceLocation VEINS = DeadMeridian.id("textures/misc/infection_veins.png");

    @Override
    public void render(GuiGraphics graphics, DeltaTracker deltaTracker) {
        Player player = Minecraft.getInstance().player;
        if (player == null || Minecraft.getInstance().options.hideGui) {
            return;
        }
        MobEffectInstance infection = player.getEffect(ModEffects.INFECTION);
        if (infection == null || infection.getDuration() > InfectionEffect.VEIN_STAGE) {
            return;
        }
        float progress = 1.0F - (float) infection.getDuration() / InfectionEffect.VEIN_STAGE;
        float time = player.tickCount + deltaTracker.getGameTimeDeltaPartialTick(false);
        float pulse = 0.85F + 0.15F * Mth.sin(time * (0.15F + progress * 0.25F));
        float alpha = Mth.clamp((0.3F + progress * 0.7F) * pulse, 0.0F, 1.0F);
        int width = graphics.guiWidth();
        int height = graphics.guiHeight();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.depthMask(false);
        graphics.setColor(1.0F, 1.0F, 1.0F, alpha);
        graphics.blit(VEINS, 0, 0, 0, 0.0F, 0.0F, width, height, width, height);
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
    }
}
