package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.TurretBlock;
import com.eygarxion.deadmeridian.entity.Seat;
import com.eygarxion.deadmeridian.network.TurretFire;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.network.PacketDistributor;


@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class TurretControls {
    private TurretControls() {
    }

    public static boolean manning(LocalPlayer player) {
        return player != null && player.getVehicle() instanceof Seat seat
                && player.level().getBlockState(seat.blockPosition()).getBlock() instanceof TurretBlock;
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (minecraft.screen != null || !manning(player)) {
            return;
        }
        if (minecraft.options.keyAttack.isDown()) {
            PacketDistributor.sendToServer(new TurretFire(player.getYRot(), player.getXRot()));
        }
    }

    @SubscribeEvent
    public static void onCrosshair(RenderGuiLayerEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (!event.getName().equals(VanillaGuiLayers.CROSSHAIR) || !manning(minecraft.player)
                || !minecraft.options.getCameraType().isFirstPerson()) {
            return;
        }
        GuiGraphics g = event.getGuiGraphics();
        int cx = g.guiWidth() / 2;
        int cy = g.guiHeight() / 2;
        int color = 0xC8E0D070;
        int r = 14;
        for (int i = 0; i < 64; i++) {
            double a = i * Math.PI * 2.0 / 64.0;
            int x = cx + (int) Math.round(Math.cos(a) * r);
            int y = cy + (int) Math.round(Math.sin(a) * r);
            g.fill(x, y, x + 1, y + 1, color);
        }
        g.fill(cx - r - 6, cy, cx - r - 1, cy + 1, color);
        g.fill(cx + r + 2, cy, cx + r + 7, cy + 1, color);
        g.fill(cx, cy + r + 2, cx + 1, cy + r + 7, color);
    }

    @SubscribeEvent
    public static void onHand(RenderHandEvent event) {
        if (manning(Minecraft.getInstance().player)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onInteract(InputEvent.InteractionKeyMappingTriggered event) {
        if (event.isAttack() && manning(Minecraft.getInstance().player)) {
            event.setCanceled(true);
            event.setSwingHand(false);
        }
    }
}
