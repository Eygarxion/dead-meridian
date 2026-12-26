package com.eygarxion.deadmeridian.client.menu;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.Voices;
import com.mojang.logging.LogUtils;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import org.slf4j.Logger;
import java.io.Reader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;


public final class RadioBroadcast {
    private static final int FIRST_DELAY = 140;
    private static final int MIN_GAP = 500;
    private static final int MAX_GAP = 900;
    private static final int PANEL_WIDTH = 228;
    private static final long FADE = 1500L;

    private record Line(String text, float seconds) {
    }

    private static final Logger LOGGER = LogUtils.getLogger();
    private static final RandomSource RANDOM = RandomSource.create();
    private static final Map<String, List<Line>> LINES = new HashMap<>();
    private static boolean loaded;
    private static int countdown = FIRST_DELAY;
    private static int last = -1;
    private static SoundInstance playing;
    private static Line current;
    private static long started;
    private static long ended;

    private RadioBroadcast() {
    }

    private static void load() {
        loaded = true;
        try (Reader reader = Minecraft.getInstance().getResourceManager().openAsReader(DeadMeridian.id("radio/broadcasts.json"))) {
            JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
            for (Map.Entry<String, JsonElement> entry : root.entrySet()) {
                List<Line> list = new ArrayList<>();
                JsonArray array = entry.getValue().getAsJsonArray();
                for (JsonElement element : array) {
                    JsonObject line = element.getAsJsonObject();
                    list.add(new Line(line.get("text").getAsString(), line.get("seconds").getAsFloat()));
                }
                LINES.put(entry.getKey(), list);
            }
        } catch (Exception exception) {
            LOGGER.warn("Radio broadcasts unavailable", exception);
        }
    }

    public static void tick(boolean onMenu) {
        Minecraft minecraft = Minecraft.getInstance();
        if (!onMenu) {
            stop();
            countdown = FIRST_DELAY;
            return;
        }
        if (!loaded) {
            load();
        }
        if (playing != null) {
            // with the voices turned down nothing plays, but the text should still stay long enough to read
            if (!minecraft.getSoundManager().isActive(playing) && Util.getMillis() - started > current.seconds() * 1000.0F) {
                playing = null;
                ended = Util.getMillis();
                countdown = Mth.nextInt(RANDOM, MIN_GAP, MAX_GAP);
            }
            return;
        }
        if (--countdown > 0) {
            return;
        }
        String language = Voices.language();
        List<Line> lines = LINES.get(language);
        if (lines == null || lines.isEmpty()) {
            countdown = MAX_GAP;
            return;
        }
        int index = RANDOM.nextInt(lines.size());
        if (index == last && lines.size() > 1) {
            index = (index + 1 + RANDOM.nextInt(lines.size() - 1)) % lines.size();
        }
        last = index;
        current = lines.get(index);
        playing = new SimpleSoundInstance(DeadMeridian.id("radio." + language + "." + index), SoundSource.VOICE, 1.0F, 1.0F,
                RANDOM, false, 0, SoundInstance.Attenuation.NONE, 0.0, 0.0, 0.0, true);
        minecraft.getSoundManager().play(playing);
        started = Util.getMillis();
        ended = 0L;
    }

    public static void stop() {
        if (playing != null) {
            Minecraft.getInstance().getSoundManager().stop(playing);
            playing = null;
        }
        current = null;
    }

    public static void render(GuiGraphics graphics, Font font, float fade) {
        if (current == null) {
            return;
        }
        long now = Util.getMillis();
        float alpha = fade;
        if (playing == null) {
            alpha *= 1.0F - Mth.clamp((now - ended) / (float) FADE - 1.0F, 0.0F, 1.0F);
            if (alpha <= 0.01F) {
                current = null;
                return;
            }
        }
        float progress = Mth.clamp((now - started) / (current.seconds() * 1000.0F), 0.0F, 1.0F);
        String header = Component.translatable("menu.deadmeridian.radio").getString();
        List<FormattedCharSequence> rows = font.split(FormattedText.of("“" + current.text() + "”"), PANEL_WIDTH - 16);
        int x = 8;
        int y = 8;
        int height = 26 + rows.size() * 10;
        int a = (int) (alpha * 255.0F);
        if (a < 5) {
            return;
        }
        graphics.fill(x, y, x + PANEL_WIDTH, y + height, (int) (alpha * 0.72F * 255.0F) << 24 | 0x0B0A09);
        graphics.fill(x, y, x + 2, y + height, a << 24 | 0x8E1414);
        graphics.fill(x + 2, y + height - 1, x + PANEL_WIDTH, y + height, (a / 3) << 24 | 0x8E1414);
        boolean blink = playing != null && (now / 500L) % 2 == 0;
        graphics.drawString(font, "●", x + 7, y + 6, (blink ? a : a / 4) << 24 | 0xE02020, false);
        graphics.drawString(font, header, x + 17, y + 6, a << 24 | 0xD8CFC4, false);
        String freq = "FM 98.6";
        graphics.drawString(font, freq, x + PANEL_WIDTH - 8 - font.width(freq), y + 6, a << 24 | 0x7D766E, false);
        if (playing != null) {
            int bars = 9;
            int bx = x + PANEL_WIDTH - 16 - font.width(freq) - bars * 3;
            for (int i = 0; i < bars; i++) {
                float wave = Mth.abs(Mth.sin(now / 95.0F + i * 1.7F)) * 0.6F + RANDOM.nextFloat() * 0.4F;
                int h = 1 + Math.round(wave * 6.0F);
                graphics.fill(bx + i * 3, y + 13 - h, bx + i * 3 + 2, y + 13, (a * 3 / 4) << 24 | 0xB83030);
            }
        }
        int total = 0;
        for (FormattedCharSequence row : rows) {
            total += length(row);
        }
        int reveal = playing == null ? total : Math.round(total * Math.min(1.0F, progress * 1.08F));
        int ty = y + 20;
        for (FormattedCharSequence row : rows) {
            int size = length(row);
            String text = text(row);
            if (reveal < size) {
                text = text.substring(0, Math.max(0, reveal));
            }
            reveal -= size;
            graphics.drawString(font, text, x + 8, ty, a << 24 | 0xBEB6AB, false);
            ty += 10;
            if (reveal <= 0) {
                break;
            }
        }
    }

    private static int length(FormattedCharSequence row) {
        return text(row).length();
    }

    private static String text(FormattedCharSequence row) {
        StringBuilder builder = new StringBuilder();
        row.accept((index, style, codePoint) -> {
            builder.appendCodePoint(codePoint);
            return true;
        });
        return builder.toString();
    }
}
