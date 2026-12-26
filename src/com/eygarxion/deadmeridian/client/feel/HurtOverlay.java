package com.eygarxion.deadmeridian.client.feel;

import com.eygarxion.deadmeridian.Combat;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.math.Axis;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;

@EventBusSubscriber(modid = Combat.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class HurtOverlay {
    private static final ResourceLocation VIGNETTE = texture("vignette");
    private static final ResourceLocation INDICATOR = texture("indicator");
    private static final ResourceLocation[] BLOOD = {texture("blood_0"), texture("blood_1"), texture("blood_2"), texture("blood_3")};
    private static final ResourceLocation[] SCRATCH = {texture("scratch_0"), texture("scratch_1")};

    private HurtOverlay() {
    }

    private static ResourceLocation texture(String name) {
        return ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "textures/gui/feel/" + name + ".png");
    }

    @SubscribeEvent
    public static void onRegister(RegisterGuiLayersEvent event) {
        event.registerAbove(VanillaGuiLayers.CAMERA_OVERLAYS, ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "hurt_feel"), HurtOverlay::screen);
        event.registerAbove(VanillaGuiLayers.CROSSHAIR, ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "hurt_direction"),
                HurtOverlay::direction);
    }

    private static void screen(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (!HurtFeel.watching(mc) || mc.options.hideGui) {
            return;
        }
        float partial = delta.getGameTimeDeltaPartialTick(false);
        float s = Math.min(1.0F, HurtFeel.scale());
        int w = graphics.guiWidth();
        int h = graphics.guiHeight();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableDepthTest();
        for (HurtFeel.Splat splat : HurtFeel.SPLATS) {
            float left = splat.life - partial;
            float alpha = Mth.clamp(left / 40.0F, 0.0F, 1.0F) * Math.min(1.0F, (splat.total - left) / 3.0F + 0.4F) * 0.88F * s;
            if (alpha <= 0.01F) {
                continue;
            }
            float size = Math.min(w, h) * 0.5F * splat.size;
            float drip = splat.scratch ? 0.0F : (splat.total - left) * 0.04F;
            graphics.pose().pushPose();
            graphics.pose().translate(splat.x * w, splat.y * h + drip, 0.0F);
            graphics.pose().mulPose(Axis.ZP.rotationDegrees(splat.angle));
            graphics.pose().scale(size / 256.0F, size / 256.0F, 1.0F);
            graphics.setColor(1.0F, 1.0F, 1.0F, alpha);
            graphics.blit(splat.scratch ? SCRATCH[splat.texture] : BLOOD[splat.texture], -128, -128, 256, 256, 0.0F, 0.0F, 256, 256, 256, 256);
            graphics.pose().popPose();
        }
        float pulse = Mth.lerp(partial, HurtFeel.prevPulse, HurtFeel.pulse);
        float bleed = Mth.lerp(partial, HurtFeel.prevBleedPulse, HurtFeel.bleedPulse);
        float danger = HurtFeel.danger;
        float red = Math.max(Mth.lerp(partial, HurtFeel.prevFlash, HurtFeel.flash) * 0.75F,
                Math.max(danger * (0.25F + 0.4F * pulse), bleed * 0.3F)) * s;
        float suppression = Mth.lerp(partial, HurtFeel.prevSuppression, HurtFeel.suppression);
        float dark = Math.max(suppression * 0.62F, Math.max(danger * 0.5F, HurtFeel.muffle() * 0.35F)) * s;
        if (dark > 0.01F) {
            graphics.setColor(0.0F, 0.0F, 0.0F, Math.min(0.9F, dark));
            graphics.blit(VIGNETTE, 0, 0, w, h, 0.0F, 0.0F, 256, 256, 256, 256);
        }
        if (red > 0.01F) {
            graphics.setColor(0.4F, 0.0F, 0.0F, Math.min(0.85F, red));
            graphics.blit(VIGNETTE, 0, 0, w, h, 0.0F, 0.0F, 256, 256, 256, 256);
        }
        if (danger > 0.05F) {
            graphics.setColor(0.18F, 0.0F, 0.0F, danger * 0.18F * s);
            graphics.blit(VIGNETTE, -w / 4, -h / 4, w + w / 2, h + h / 2, 0.0F, 0.0F, 256, 256, 256, 256);
        }
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        float white = Mth.lerp(partial, HurtFeel.prevWhite, HurtFeel.white);
        if (white > 0.01F) {
            graphics.fill(0, 0, w, h, (int) (Math.min(0.85F, white) * 255) << 24 | 0xF4F1E8);
        }
        RenderSystem.enableDepthTest();
        RenderSystem.disableBlend();
    }

    private static void direction(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (!HurtFeel.watching(mc) || mc.options.hideGui || HurtFeel.MARKERS.isEmpty()) {
            return;
        }
        float partial = delta.getGameTimeDeltaPartialTick(false);
        float cx = graphics.guiWidth() / 2.0F;
        float cy = graphics.guiHeight() / 2.0F;
        float radius = Math.min(graphics.guiWidth(), graphics.guiHeight()) * 0.16F;
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        for (HurtFeel.Marker marker : HurtFeel.MARKERS) {
            float left = marker.life - partial;
            float alpha = Mth.clamp(left / 20.0F, 0.0F, 1.0F) * 0.9F;
            if (alpha <= 0.01F) {
                continue;
            }
            float angle = HurtFeel.relative(mc.player, marker.from, partial);
            graphics.pose().pushPose();
            graphics.pose().translate(cx, cy, 0.0F);
            graphics.pose().mulPose(Axis.ZP.rotationDegrees(angle));
            graphics.setColor(0.85F, 0.06F, 0.04F, alpha);
            graphics.blit(INDICATOR, -48, (int) -radius - 18, 96, 36, 0.0F, 0.0F, 128, 48, 128, 48);
            graphics.pose().popPose();
        }
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        RenderSystem.disableBlend();
    }
}
