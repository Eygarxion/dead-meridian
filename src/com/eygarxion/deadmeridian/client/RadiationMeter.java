package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.network.RadiationReading;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;


public class RadiationMeter implements LayeredDraw.Layer {
    private static final int SEGMENTS = 12;
    private static float dose;
    private static boolean shielded;
    private static long lastReading = -1000;

    public static void accept(RadiationReading reading) {
        dose = reading.dose();
        shielded = reading.shielded();
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level != null) {
            lastReading = minecraft.level.getGameTime();
        }
    }

    private static boolean active(Minecraft minecraft) {
        return minecraft.level != null && minecraft.level.getGameTime() - lastReading < 50;
    }

    private static float level() {
        return Mth.clamp((float) (Math.log10(Math.max(dose, 0.01F)) + 1.0) / 8.0F, 0.0F, 1.0F);
    }

    static void tick(Minecraft minecraft) {
        if (!active(minecraft) || minecraft.player == null || minecraft.isPaused()) {
            return;
        }
        float clicksPerTick = 0.04F + level() * level() * 1.6F;
        int clicks = (int) clicksPerTick + (minecraft.player.getRandom().nextFloat() < clicksPerTick % 1.0F ? 1 : 0);
        for (int i = 0; i < Math.min(clicks, 2); i++) {
            float pitch = 0.9F + minecraft.player.getRandom().nextFloat() * 0.25F;
            minecraft.getSoundManager().play(SimpleSoundInstance.forUI(ModSounds.GEIGER_CLICK.get(), pitch, 0.35F));
        }
    }

    private static String format(float microSievert) {
        if (microSievert >= 1_000_000.0F) {
            return String.format("%.2f Sv/h", microSievert / 1_000_000.0F);
        }
        if (microSievert >= 1000.0F) {
            return String.format("%.1f mSv/h", microSievert / 1000.0F);
        }
        return String.format("%.2f µSv/h", microSievert);
    }

    @Override
    public void render(GuiGraphics graphics, DeltaTracker deltaTracker) {
        Minecraft minecraft = Minecraft.getInstance();
        if (!active(minecraft) || minecraft.options.hideGui) {
            return;
        }
        Font font = minecraft.font;
        int x = 4;
        int y = graphics.guiHeight() - 40;
        float level = level();
        int color = level < 0.4F ? 0x7CE05A : level < 0.7F ? 0xF0C846 : 0xF04A3C;
        graphics.fill(x, y, x + 110, y + 36, 0x90101214);
        graphics.renderOutline(x, y, 110, 36, 0x60FFFFFF);
        graphics.renderItem(new ItemStack(ModItems.GEIGER_COUNTER.get()), x + 3, y + 3);
        graphics.drawString(font, Component.translatable("hud.deadmeridian.radiation"), x + 22, y + 4, 0xE0E0E0);
        graphics.drawString(font, format(dose), x + 22, y + 14, color);
        int lit = Math.round(level * SEGMENTS);
        for (int i = 0; i < SEGMENTS; i++) {
            int segment = i < lit ? (i < 5 ? 0xFF7CE05A : i < 9 ? 0xFFF0C846 : 0xFFF04A3C) : 0xFF3A3C40;
            graphics.fill(x + 4 + i * 8, y + 27, x + 10 + i * 8, y + 32, segment);
        }
        if (shielded) {
            graphics.drawString(font, Component.translatable("hud.deadmeridian.radiation.shielded"), x + 4, y - 10, 0x7CE05A);
        }
    }
}
