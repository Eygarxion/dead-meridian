package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.projectile.SmokeGrenade;
import com.eygarxion.deadmeridian.registry.ModEffects;
import net.minecraft.client.Camera;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.util.Mth;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ViewportEvent;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class SmokeView implements LayeredDraw.Layer {
    private static final float FOG_RED = 0.6F;
    private static final float FOG_GREEN = 0.6F;
    private static final float FOG_BLUE = 0.58F;

    static float density(Vec3 point, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null) {
            return 0.0F;
        }
        float best = minecraft.player != null && minecraft.player.hasEffect(ModEffects.SMOKE_BLIND) ? 0.85F : 0.0F;
        for (SmokeGrenade smoke : minecraft.level.getEntitiesOfClass(SmokeGrenade.class,
                new AABB(point, point).inflate(SmokeGrenade.MAX_RADIUS + 2.0))) {
            best = Math.max(best, smoke.densityAt(point, partialTick));
        }
        return best;
    }

    @SubscribeEvent
    public static void onRenderFog(ViewportEvent.RenderFog event) {
        Camera camera = event.getCamera();
        if (camera.getFluidInCamera() != FogType.NONE) {
            return;
        }
        float d = density(camera.getPosition(), (float) event.getPartialTick());
        if (d <= 0.0F) {
            return;
        }
        event.setNearPlaneDistance(Mth.lerp(d, event.getNearPlaneDistance(), -2.0F));
        event.setFarPlaneDistance(Mth.lerp(d, event.getFarPlaneDistance(), 1.2F));
        event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onFogColor(ViewportEvent.ComputeFogColor event) {
        float d = density(event.getCamera().getPosition(), (float) event.getPartialTick());
        if (d <= 0.0F) {
            return;
        }
        event.setRed(Mth.lerp(d, event.getRed(), FOG_RED));
        event.setGreen(Mth.lerp(d, event.getGreen(), FOG_GREEN));
        event.setBlue(Mth.lerp(d, event.getBlue(), FOG_BLUE));
    }

    @Override
    public void render(GuiGraphics graphics, DeltaTracker deltaTracker) {
        Minecraft minecraft = Minecraft.getInstance();
        float d = density(minecraft.gameRenderer.getMainCamera().getPosition(), deltaTracker.getGameTimeDeltaPartialTick(false));
        if (d <= 0.0F) {
            return;
        }
        int alpha = (int) (d * 205.0F);
        graphics.fill(0, 0, graphics.guiWidth(), graphics.guiHeight(), alpha << 24 | 0x989894);
    }
}
