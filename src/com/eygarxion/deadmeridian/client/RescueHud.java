package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.RescueMarker;
import net.minecraft.client.Camera;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Map;

public class RescueHud implements LayeredDraw.Layer {
    private static final ResourceLocation ICON = DeadMeridian.id("textures/gui/rescue_marker.png");
    private static final Map<Integer, BlockPos> MARKERS = new HashMap<>();

    public static void accept(RescueMarker marker) {
        if (marker.active()) {
            MARKERS.put(marker.id(), marker.pos());
        } else {
            MARKERS.remove(marker.id());
        }
    }

    public static void clear() {
        MARKERS.clear();
    }

    @Override
    public void render(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft minecraft = Minecraft.getInstance();
        if (MARKERS.isEmpty() || minecraft.player == null || minecraft.options.hideGui) {
            return;
        }
        Camera camera = minecraft.gameRenderer.getMainCamera();
        int width = graphics.guiWidth();
        int height = graphics.guiHeight();
        float aspect = (float) width / height;
        float focal = 1.0F / (float) Math.tan(Math.toRadians(minecraft.options.fov().get()) / 2.0);
        Quaternionf inverse = camera.rotation().conjugate(new Quaternionf());
        for (BlockPos pos : MARKERS.values()) {
            Vec3 target = Vec3.atCenterOf(pos).add(0.0, 1.2, 0.0);
            Vec3 rel = target.subtract(camera.getPosition());
            Vector3f view = new Vector3f((float) rel.x, (float) rel.y, (float) rel.z).rotate(inverse);
            float sx;
            float sy;
            if (view.z < -0.1F) {
                sx = view.x / -view.z * focal / aspect;
                sy = view.y / -view.z * focal;
            } else {
                sx = view.x >= 0.0F ? 2.0F : -2.0F;
                sy = 0.0F;
            }
            int x = Mth.clamp((int) ((0.5F + sx * 0.5F) * width), 12, width - 12);
            int y = Mth.clamp((int) ((0.5F - sy * 0.5F) * height), 12, height - 24);
            int distance = (int) Math.sqrt(minecraft.player.distanceToSqr(target));
            float pulse = 0.75F + 0.25F * Mth.sin((minecraft.player.tickCount + delta.getGameTimeDeltaPartialTick(false)) * 0.25F);
            graphics.setColor(1.0F, 1.0F, 1.0F, pulse);
            graphics.blit(ICON, x - 8, y - 8, 0, 0, 16, 16, 16, 16);
            graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
            String text = distance + "m";
            graphics.drawString(minecraft.font, text, x - minecraft.font.width(text) / 2, y + 10, 0xFFE8C840, true);
        }
    }
}
