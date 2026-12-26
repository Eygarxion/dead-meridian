package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.item.MotionSensorItem;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;

import java.util.Locale;

public class MotionScanner implements LayeredDraw.Layer {
    private static final double RANGE = 20.0;
    private static final int SCAN_TICKS = 5;
    private static final int CROWD = 7;
    private static final int CROWD_BEEP = 60;
    private static final int SEGMENTS = 12;
    private static ItemStack sensor = ItemStack.EMPTY;
    private static double nearest = RANGE;
    private static int contacts;
    private static int sinceBeep;

    static void tick(Minecraft minecraft) {
        if (minecraft.player == null || minecraft.level == null || minecraft.player.isSpectator() || !minecraft.player.isAlive()) {
            sensor = ItemStack.EMPTY;
            return;
        }
        if (minecraft.isPaused()) {
            return;
        }
        sensor = minecraft.player.getData(ModAttachments.ACCESSORIES).find(ModItems.MOTION_SENSOR.get());
        if (sensor.isEmpty()) {
            return;
        }
        if (minecraft.player.tickCount % SCAN_TICKS == 0) {
            scan(minecraft);
        }
        sinceBeep++;
        if (contacts > 0 && sinceBeep >= interval()) {
            sinceBeep = 0;
            if (!MotionSensorItem.muted(sensor)) {
                minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.NOTE_BLOCK_BIT.value(), 1.5F + 0.4F * closeness(), 0.22F));
            }
        }
    }

    private static void scan(Minecraft minecraft) {
        double best = RANGE * RANGE;
        contacts = 0;
        for (Mob mob : minecraft.level.getEntitiesOfClass(Mob.class, minecraft.player.getBoundingBox().inflate(RANGE),
                m -> m.isAlive() && m.getType().is(ModTags.ZOMBIES))) {
            double distance = mob.distanceToSqr(minecraft.player);
            if (distance <= RANGE * RANGE) {
                contacts++;
                best = Math.min(best, distance);
            }
        }
        nearest = Math.sqrt(best);
    }

    private static float closeness() {
        return contacts == 0 ? 0.0F : (float) (1.0 - nearest / RANGE);
    }

    private static int interval() {
        return contacts >= CROWD ? CROWD_BEEP : 5 + Math.round(35 * (1.0F - closeness()));
    }

    @Override
    public void render(GuiGraphics graphics, DeltaTracker deltaTracker) {
        Minecraft minecraft = Minecraft.getInstance();
        if (sensor.isEmpty() || minecraft.options.hideGui || minecraft.player == null || minecraft.player.isSpectator()) {
            return;
        }
        Font font = minecraft.font;
        int x = 4;
        int y = graphics.guiHeight() - 40;
        float close = closeness();
        int color = contacts == 0 ? 0x8A9088 : close < 0.4F ? 0x7CE05A : close < 0.7F ? 0xF0C846 : 0xF04A3C;
        Component reading = contacts == 0 ? Component.translatable("hud.deadmeridian.sensor.clear")
                : contacts >= CROWD ? Component.translatable("hud.deadmeridian.sensor.crowd", contacts)
                : Component.translatable("hud.deadmeridian.sensor.contact", String.format(Locale.ROOT, "%.0f", nearest), contacts);
        graphics.fill(x, y, x + 110, y + 36, 0x90101214);
        graphics.renderOutline(x, y, 110, 36, 0x60FFFFFF);
        graphics.renderItem(sensor, x + 3, y + 3);
        graphics.drawString(font, Component.translatable("hud.deadmeridian.sensor"), x + 22, y + 4, 0xE0E0E0);
        graphics.drawString(font, reading, x + 22, y + 14, color);
        int lit = contacts == 0 ? 0 : Math.max(1, Math.round(close * SEGMENTS));
        for (int i = 0; i < SEGMENTS; i++) {
            int segment = i < lit ? (i < 5 ? 0xFF7CE05A : i < 9 ? 0xFFF0C846 : 0xFFF04A3C) : 0xFF3A3C40;
            graphics.fill(x + 4 + i * 8, y + 27, x + 10 + i * 8, y + 32, segment);
        }
    }
}
