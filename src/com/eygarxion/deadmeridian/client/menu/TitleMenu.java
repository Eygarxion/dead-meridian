package com.eygarxion.deadmeridian.client.menu;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.client.gui.widget.ModsButton;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;


@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class TitleMenu {
    private static final ResourceLocation VIGNETTE = DeadMeridian.id("textures/gui/menu_vignette.png");
    private static final ResourceLocation LOGO = DeadMeridian.id("textures/gui/menu_logo.png");
    private static final int LIFT = 50;
    private static final Map<String, String> LABELS = Map.of(
            "menu.singleplayer", "menu.deadmeridian.singleplayer",
            "menu.multiplayer", "menu.deadmeridian.multiplayer",
            "menu.options", "menu.deadmeridian.options",
            "menu.quit", "menu.deadmeridian.quit",
            "fml.menu.mods", "menu.deadmeridian.mods");

    private static long opened;
    private static long flickerUntil;

    private TitleMenu() {
    }

    @SubscribeEvent
    public static void onInit(ScreenEvent.Init.Post event) {
        if (!(event.getScreen() instanceof TitleScreen)) {
            return;
        }
        if (opened == 0L || Minecraft.getInstance().level != null) {
            opened = Util.getMillis();
        }
        List<Button> buttons = new ArrayList<>();
        for (GuiEventListener listener : event.getListenersList()) {
            if (listener.getClass() == Button.class || listener instanceof ModsButton) {
                buttons.add((Button) listener);
            }
        }
        for (Button button : buttons) {
            event.removeListener(button);
            event.addListener(new MenuButton(button, label(button.getMessage())));
        }
        Screen screen = event.getScreen();
        int first = screen.height / 4 + 48;
        int lift = Math.max(0, first - Math.max(logoBottom(screen) + 6, first - LIFT));
        for (GuiEventListener listener : event.getListenersList()) {
            if (listener instanceof AbstractWidget widget && widget.getY() >= first - 4 && widget.getY() < screen.height - 36) {
                widget.setY(widget.getY() - lift);
            }
        }
    }

    private static int logoWidth(Screen screen) {
        return Mth.clamp(Math.round(screen.width * 0.46F), 180, 360);
    }

    private static int logoTop(Screen screen) {
        return Math.max(3, Math.round(screen.height * 0.03F));
    }

    private static int logoBottom(Screen screen) {
        return logoTop(screen) + Math.round(logoWidth(screen) / 4.0F * 0.88F);
    }

    private static Component label(Component message) {
        if (message.getContents() instanceof TranslatableContents contents) {
            String key = LABELS.get(contents.getKey());
            if (key != null) {
                return Component.translatable(key);
            }
        }
        return message;
    }

    @SubscribeEvent
    public static void onRender(ScreenEvent.Render.Post event) {
        Screen screen = event.getScreen();
        if (!(screen instanceof TitleScreen)) {
            return;
        }
        GuiGraphics graphics = event.getGuiGraphics();
        long now = Util.getMillis();
        float fade = Mth.clamp((now - opened) / 1200.0F, 0.0F, 1.0F);
        RenderSystem.enableBlend();
        graphics.setColor(1.0F, 1.0F, 1.0F, 0.35F * fade);
        graphics.blit(VIGNETTE, 0, 0, screen.width, screen.height, 0.0F, 0.0F, 256, 256, 256, 256);
        int logoWidth = logoWidth(screen);
        graphics.setColor(1.0F, 1.0F, 1.0F, fade);
        graphics.blit(LOGO, (screen.width - logoWidth) / 2, logoTop(screen), logoWidth, logoWidth / 4, 0.0F, 0.0F, 1024, 256, 1024, 256);
        if (now > flickerUntil + 2500L && Minecraft.getInstance().level == null && (now / 50L) % 173 == 0) {
            flickerUntil = now + 120L;
        }
        if (now < flickerUntil) {
            graphics.fill(0, 0, screen.width, screen.height, 0x38000000);
        }
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        RadioBroadcast.render(graphics, Minecraft.getInstance().font, fade);
        RenderSystem.disableBlend();
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        boolean menu = minecraft.level == null && minecraft.screen != null && minecraft.getOverlay() == null;
        RadioBroadcast.tick(menu);
    }
}
