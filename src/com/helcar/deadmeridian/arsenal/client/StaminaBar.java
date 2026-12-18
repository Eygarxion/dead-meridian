package com.helcar.deadmeridian.arsenal.client;

import com.helcar.deadmeridian.arsenal.Arsenal;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;


@EventBusSubscriber(modid = Arsenal.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class StaminaBar {
    private static float alpha;

    private StaminaBar() {
    }

    @SubscribeEvent
    public static void onRegister(RegisterGuiLayersEvent event) {
        event.registerAbove(VanillaGuiLayers.FOOD_LEVEL, ResourceLocation.fromNamespaceAndPath(Arsenal.MOD_ID, "stamina"), StaminaBar::render);
    }

    private static void render(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui || mc.player.isSpectator()) {
            return;
        }
        double stamina = ParkourClient.stamina();
        boolean show = stamina < 0.999 || ParkourClient.dashing();
        alpha = Math.max(0.0F, Math.min(1.0F, alpha + (show ? 0.08F : -0.04F)));
        if (alpha <= 0.01F) {
            return;
        }
        int width = 79;
        int right = graphics.guiWidth() / 2 + 90;
        int x = right - width;
        int y = graphics.guiHeight() - mc.gui.rightHeight + 4;
        int a = (int) (alpha * 230) << 24;
        int fill = (int) Math.round(width * stamina);
        int color = ParkourClient.exhausted() ? 0xB8352A : stamina < 0.25 ? 0xD9962B : 0xD8D4C4;
        graphics.fill(x - 1, y - 1, right + 1, y + 4, (int) (alpha * 170) << 24);
        graphics.fill(right - fill, y, right, y + 3, a | color);
        graphics.fill(right - fill, y, right, y + 1, (int) (alpha * 90) << 24 | 0xFFFFFF);
        mc.gui.rightHeight += 6;
    }
}
