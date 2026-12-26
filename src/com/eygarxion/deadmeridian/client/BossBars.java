package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.LerpingBossEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.CustomizeGuiOverlayEvent;

import java.util.Map;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class BossBars {
    private static final int FRAME_W = 206;
    private static final int FRAME_H = 16;
    private static final int BAR_W = 182;
    private static final int BAR_H = 6;

    private record Theme(ResourceLocation texture, int color, float scroll) {
    }

    private static final Map<String, Theme> THEMES = Map.of(
            "entity.deadmeridian.meltdown", theme("meltdown", 0xB6FF4A, 0.6F),
            "entity.deadmeridian.abomination", theme("abomination", 0xF05A50, 0.25F),
            "entity.deadmeridian.bulwark", theme("bulwark", 0xE6E2D6, 0.0F),
            "entity.deadmeridian.drifter", theme("drifter", 0xC9A2FF, 0.4F),
            "entity.deadmeridian.runaway", theme("runaway", 0xF0A050, 0.9F),
            "entity.deadmeridian.brood_mother", theme("brood_mother", 0xF090B8, 0.3F),
            "entity.deadmeridian.subject_zero", theme("subject_zero", 0x8CE6FF, 1.2F));

    private BossBars() {
    }

    private static Theme theme(String name, int color, float scroll) {
        return new Theme(DeadMeridian.id("textures/gui/bossbar/" + name + ".png"), color, scroll);
    }

    @SubscribeEvent
    public static void onBossBar(CustomizeGuiOverlayEvent.BossEventProgress event) {
        LerpingBossEvent boss = event.getBossEvent();
        Component name = boss.getName();
        if (!(name.getContents() instanceof TranslatableContents contents)) {
            return;
        }
        Theme theme = THEMES.get(contents.getKey());
        if (theme == null) {
            return;
        }
        event.setCanceled(true);
        GuiGraphics graphics = event.getGuiGraphics();
        Minecraft minecraft = Minecraft.getInstance();
        int width = graphics.guiWidth();
        int barX = width / 2 - BAR_W / 2;
        int y = event.getY() + 4;
        int frameX = width / 2 - FRAME_W / 2;
        graphics.blit(theme.texture(), frameX, y - 5, 0, 0, FRAME_W, FRAME_H, 256, 32);
        graphics.blit(theme.texture(), barX, y, 0, 24, BAR_W, BAR_H, 256, 32);
        int fill = Mth.ceil(Mth.clamp(boss.getProgress(), 0.0F, 1.0F) * BAR_W);
        if (fill > 0) {
            float time = minecraft.level == null ? 0 : (minecraft.level.getGameTime() + event.getPartialTick().getGameTimeDeltaPartialTick(false));
            int offset = Mth.floor(time * theme.scroll()) & 63;
            graphics.blit(theme.texture(), barX, y, offset, 16, fill, BAR_H, 256, 32);
        }
        int textWidth = minecraft.font.width(name);
        graphics.drawString(minecraft.font, name, width / 2 - textWidth / 2, y - 14, theme.color(), true);
        event.setIncrement(FRAME_H + 14);
    }
}
