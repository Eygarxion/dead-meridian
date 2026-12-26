package com.eygarxion.deadmeridian.client.menu;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;

import java.util.ArrayList;
import java.util.List;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class MenuLayout {
    private MenuLayout() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onInit(ScreenEvent.Init.Post event) {
        Screen screen = event.getScreen();
        if (!(screen instanceof TitleScreen)) {
            return;
        }
        AbstractWidget single = null;
        AbstractWidget multi = null;
        AbstractWidget mods = null;
        List<AbstractWidget> realms = new ArrayList<>();
        for (GuiEventListener listener : event.getListenersList()) {
            if (!(listener instanceof AbstractWidget widget)) {
                continue;
            }
            String key = widget.getMessage().getContents() instanceof TranslatableContents contents ? contents.getKey() : "";
            switch (key) {
                case "menu.singleplayer", "menu.deadmeridian.singleplayer" -> single = widget;
                case "menu.multiplayer", "menu.deadmeridian.multiplayer" -> multi = widget;
                case "fml.menu.mods", "menu.deadmeridian.mods" -> mods = widget;
                case "menu.online" -> realms.add(widget);
                default -> {
                }
            }
        }
        if (single == null || multi == null) {
            return;
        }
        for (AbstractWidget widget : realms) {
            event.removeListener(widget);
        }
        int top = Math.min(single.getY(), multi.getY());
        int x = screen.width / 2 - 100;
        AbstractWidget[] column = {single, multi, mods};
        for (int i = 0; i < column.length; i++) {
            if (column[i] != null) {
                column[i].setX(x);
                column[i].setY(top + 24 * i);
                column[i].setWidth(200);
            }
        }
    }
}
