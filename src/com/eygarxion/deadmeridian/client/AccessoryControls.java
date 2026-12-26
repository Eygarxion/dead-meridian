package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.OpenAccessories;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.ImageButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.components.WidgetSprites;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.network.PacketDistributor;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class AccessoryControls {
    public static final KeyMapping GOGGLES = new KeyMapping("key.deadmeridian.goggles", InputConstants.Type.KEYSYM, InputConstants.KEY_N,
            "key.categories.deadmeridian");
    public static final KeyMapping OPEN = new KeyMapping("key.deadmeridian.accessories", InputConstants.Type.KEYSYM, InputConstants.KEY_J,
            "key.categories.deadmeridian");
    static final WidgetSprites SPRITES = new WidgetSprites(DeadMeridian.id("accessories_button"), DeadMeridian.id("accessories_button_highlighted"));
    private static ImageButton button;

    private AccessoryControls() {
    }

    @SubscribeEvent
    public static void onScreenInit(ScreenEvent.Init.Post event) {
        if (event.getScreen() instanceof InventoryScreen screen) {
            button = new ImageButton(screen.getGuiLeft() + 63, screen.getGuiTop() + 9, 11, 11, SPRITES,
                    b -> PacketDistributor.sendToServer(OpenAccessories.INSTANCE));
            button.setTooltip(Tooltip.create(Component.translatable("container.deadmeridian.accessories")));
            event.addListener(button);
        }
    }

    @SubscribeEvent
    public static void onScreenRender(ScreenEvent.Render.Pre event) {
        if (event.getScreen() instanceof InventoryScreen screen && button != null) {
            button.setPosition(screen.getGuiLeft() + 63, screen.getGuiTop() + 9);
        }
    }

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        while (OPEN.consumeClick()) {
            if (minecraft.player != null && minecraft.screen == null) {
                PacketDistributor.sendToServer(OpenAccessories.INSTANCE);
            }
        }
        while (GOGGLES.consumeClick()) {
            if (minecraft.player != null && minecraft.screen == null) {
                GogglesAnimation.press(minecraft);
            }
        }
        RadiationMeter.tick(minecraft);
        MotionScanner.tick(minecraft);
    }
}
