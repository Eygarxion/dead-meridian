package com.eygarxion.deadmeridian.client.menu;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.eygarxion.deadmeridian.DeadMeridian;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.logging.LogUtils;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Mth;
import org.lwjgl.opengl.GL11;
import org.lwjgl.stb.STBImage;
import org.lwjgl.system.MemoryStack;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.Logger;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.ByteBuffer;
import java.nio.IntBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;


public final class MenuFilm {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String ROOT = "textures/gui/menu/";
    private static final ResourceLocation PLATE = DeadMeridian.id("dynamic/menu_plate");
    private static final ResourceLocation[] MIST = {DeadMeridian.id(ROOT + "mist0.png"), DeadMeridian.id(ROOT + "mist1.png"), DeadMeridian.id(ROOT + "mist2.png")};
    private static final ResourceLocation GLOW = DeadMeridian.id(ROOT + "lamp_glow.png");
    private static final int WIDTH = 1920;
    private static final int HEIGHT = 1080;
    private static final float FOCUS_X = 0.40F;
    private static final float FOCUS_Y = 0.56F;
    private static final int MOTES = 26;

    private static DynamicTexture plate;
    private static boolean still;
    private static boolean failed;
    private static boolean animated;
    private static boolean unavailable;
    private static CompletableFuture<Film> pending;
    private static Film film;
    private static long started;

    private MenuFilm() {
    }

    public static boolean render(GuiGraphics graphics, int width, int height) {
        if (failed) {
            return false;
        }
        try {
            draw(graphics, width, height);
            return !failed;
        } catch (RuntimeException e) {
            LOGGER.error("Menu scene failed, falling back to the vanilla panorama", e);
            failed = true;
            return false;
        }
    }

    private static void draw(GuiGraphics graphics, int width, int height) {
        Minecraft minecraft = Minecraft.getInstance();
        boolean wanted = MenuConfig.animated() && !unavailable;
        if (plate == null) {
            plate = new DynamicTexture(WIDTH, HEIGHT, false);
            minecraft.getTextureManager().register(PLATE, plate);
            plate.setFilter(true, false);
            still = show("still.jpg");
            if (!still) {
                failed = true;
                return;
            }
        }
        if (wanted != animated) {
            animated = wanted;
            if (wanted) {
                if (film == null && pending == null) {
                    ResourceManager manager = minecraft.getResourceManager();
                    pending = CompletableFuture.supplyAsync(() -> Film.read(manager), Util.ioPool());
                }
            } else if (!still) {
                still = show("still.jpg");
            }
        }
        if (animated && film == null && pending != null && pending.isDone()) {
            film = pending.join();
            pending = null;
            if (film == null) {
                animated = false;
                unavailable = true;
            }
        }
        boolean playing = animated && film != null;
        if (playing && still) {
            still = !show("plate.jpg");
            started = Util.getMillis();
        }
        float time = playing ? (Util.getMillis() - started) % (long) (film.loop * 1000.0F) / 1000.0F : 0.0F;
        float zoom = playing ? 1.0F + 0.006F * (1.0F - Mth.cos(time / film.loop * Mth.TWO_PI)) : 1.0F;
        float scale = Math.max(width / (float) WIDTH, height / (float) HEIGHT) * zoom;
        float seenW = width / scale;
        float seenH = height / scale;
        float left = Mth.clamp(FOCUS_X * WIDTH - seenW / 2.0F, 0.0F, WIDTH - seenW);
        float top = Mth.clamp(FOCUS_Y * HEIGHT - seenH / 2.0F, 0.0F, HEIGHT - seenH);
        graphics.pose().pushPose();
        graphics.pose().scale(scale, scale, 1.0F);
        graphics.pose().translate(-left, -top, 0.0F);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        graphics.blit(PLATE, 0, 0, WIDTH, HEIGHT, 0.0F, 0.0F, WIDTH, HEIGHT, WIDTH, HEIGHT);
        if (playing) {
            boolean ambience = MenuConfig.ambience();
            if (ambience) {
                mist(graphics, time);
                glow(graphics);
            }
            float position = time * film.fps;
            int frame = Mth.floor(position) % film.frames;
            float blend = position - Mth.floor(position);
            for (Layer layer : film.layers) {
                layer.draw(graphics, frame, blend, film.frames);
            }
            RenderSystem.defaultBlendFunc();
            graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
            if (ambience) {
                motes(graphics, time);
            }
        }
        graphics.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        graphics.pose().popPose();
    }

    private static void mist(GuiGraphics graphics, float time) {
        float phase = time / film.loop * MIST.length;
        float drift = Mth.sin(time / film.loop * Mth.TWO_PI) * 14.0F;
        for (int i = 0; i < MIST.length; i++) {
            float distance = Math.abs(phase - i);
            distance = Math.min(distance, MIST.length - distance);
            float weight = 1.0F - distance;
            if (weight <= 0.0F) {
                continue;
            }
            graphics.setColor(1.0F, 1.0F, 1.0F, weight);
            graphics.pose().pushPose();
            graphics.pose().translate(drift * (i - 1), 0.0F, 0.0F);
            graphics.blit(MIST[i], -32, 0, WIDTH + 64, HEIGHT, 0.0F, 0.0F, 480, 270, 480, 270);
            graphics.pose().popPose();
        }
    }

    private static void glow(GuiGraphics graphics) {
        long now = Util.getMillis();
        float slow = 0.5F + 0.5F * Mth.sin(now / 900.0F);
        float jitter = noise(now / 70L);
        float level = 0.42F + 0.16F * slow + 0.12F * jitter;
        long beat = now / 110L;
        if (noise(beat / 9L * 31L + 7L) > 0.78F && noise(beat) > 0.45F) {
            level *= 0.25F;
        }
        int size = film.lampSize;
        graphics.setColor(1.0F, 1.0F, 1.0F, Mth.clamp(level, 0.0F, 1.0F));
        graphics.blit(GLOW, film.lampX - size / 2, film.lampY - size / 2, size, size, 0.0F, 0.0F, 128, 128, 128, 128);
        // the wet street flickers with it
        int[] puddle = film.puddle;
        if (puddle != null) {
            graphics.setColor(1.0F, 1.0F, 1.0F, Mth.clamp(level * 0.7F, 0.0F, 1.0F));
            graphics.blit(GLOW, puddle[0] - puddle[2] / 2, puddle[1] - puddle[3] / 2, puddle[2], puddle[3], 0.0F, 0.0F, 128, 128, 128, 128);
        }
    }

    private static void motes(GuiGraphics graphics, float time) {
        float turn = time / film.loop;
        for (int i = 0; i < MOTES; i++) {
            float seed = noise(i * 7919L + 13L);
            float other = noise(i * 104729L + 5L);
            int laps = 1 + (int) (seed * 3.0F);
            float along = (other + turn * laps) % 1.0F;
            float x = (seed * 1.35F - 0.2F + along * 0.22F) * WIDTH + Mth.sin((turn * (2 + i % 3) + other) * Mth.TWO_PI) * 26.0F;
            float y = (1.05F - along * 1.15F) * HEIGHT * (0.55F + 0.45F * other) + HEIGHT * 0.2F * seed;
            float fade = Mth.sin(along * Mth.PI);
            int size = 2 + i % 3;
            int alpha = (int) (fade * (50 + 70 * other));
            if (alpha < 6) {
                continue;
            }
            int color = i % 5 == 0 ? 0xE8A060 : 0xB9C4C6;
            graphics.fill((int) x, (int) y, (int) x + size, (int) y + size, alpha << 24 | color);
        }
        graphics.flush();
    }

    private static float noise(long n) {
        n = (n << 13) ^ n;
        long v = n * (n * n * 15731L + 789221L) + 1376312589L;
        return (v & 0x7FFFFFFFL) / (float) 0x7FFFFFFF;
    }

    private static boolean show(String name) {
        ByteBuffer bytes = bytes(Minecraft.getInstance().getResourceManager(), DeadMeridian.id(ROOT + name));
        if (bytes == null) {
            return false;
        }
        try (MemoryStack stack = MemoryStack.stackPush()) {
            IntBuffer w = stack.mallocInt(1);
            IntBuffer h = stack.mallocInt(1);
            IntBuffer c = stack.mallocInt(1);
            ByteBuffer pixels = STBImage.stbi_load_from_memory(bytes, w, h, c, 4);
            if (pixels == null) {
                return false;
            }
            if (w.get(0) != WIDTH || h.get(0) != HEIGHT) {
                STBImage.stbi_image_free(pixels);
                return false;
            }
            upload(plate, MemoryUtil.memAddress(pixels), WIDTH, HEIGHT);
            STBImage.stbi_image_free(pixels);
            return true;
        } finally {
            MemoryUtil.memFree(bytes);
        }
    }

    private static void upload(DynamicTexture texture, long address, int width, int height) {
        RenderSystem.bindTexture(texture.getId());
        GlStateManager._pixelStore(GL11.GL_UNPACK_ROW_LENGTH, 0);
        GlStateManager._pixelStore(GL11.GL_UNPACK_SKIP_ROWS, 0);
        GlStateManager._pixelStore(GL11.GL_UNPACK_SKIP_PIXELS, 0);
        GlStateManager._pixelStore(GL11.GL_UNPACK_ALIGNMENT, 4);
        GlStateManager._texSubImage2D(GL11.GL_TEXTURE_2D, 0, 0, 0, width, height, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, address);
    }

    private static ByteBuffer bytes(ResourceManager manager, ResourceLocation id) {
        Optional<Resource> resource = manager.getResource(id);
        if (resource.isEmpty()) {
            return null;
        }
        try (InputStream in = resource.get().open()) {
            byte[] data = in.readAllBytes();
            ByteBuffer buffer = MemoryUtil.memAlloc(data.length);
            buffer.put(data).flip();
            return buffer;
        } catch (IOException e) {
            return null;
        }
    }

    private record Film(float fps, int frames, float loop, int lampX, int lampY, int lampSize, int[] puddle, List<Layer> layers) {
        static Film read(ResourceManager manager) {
            long begin = Util.getMillis();
            Optional<Resource> index = manager.getResource(DeadMeridian.id(ROOT + "film.json"));
            if (index.isEmpty()) {
                return null;
            }
            List<Layer> layers = new ArrayList<>();
            try (Reader reader = new InputStreamReader(index.get().open(), StandardCharsets.UTF_8)) {
                JsonObject root = JsonParser.parseReader(reader).getAsJsonObject();
                int frames = root.get("frames").getAsInt();
                float fps = root.get("fps").getAsFloat();
                JsonArray lamp = root.getAsJsonArray("lamp");
                JsonArray wet = root.getAsJsonArray("puddle");
                int[] puddle = wet == null ? null : new int[]{wet.get(0).getAsInt(), wet.get(1).getAsInt(), wet.get(2).getAsInt(), wet.get(3).getAsInt()};
                long total = 0L;
                for (var element : root.getAsJsonArray("layers")) {
                    JsonObject object = element.getAsJsonObject();
                    String name = object.get("name").getAsString();
                    JsonArray rects = object.getAsJsonArray("rects");
                    int[][] boxes = new int[frames][];
                    ByteBuffer[] images = new ByteBuffer[frames];
                    for (int i = 0; i < frames; i++) {
                        JsonArray r = rects.get(i).getAsJsonArray();
                        boxes[i] = new int[]{r.get(0).getAsInt(), r.get(1).getAsInt(), r.get(2).getAsInt(), r.get(3).getAsInt()};
                        images[i] = bytes(manager, DeadMeridian.id(ROOT + name + "/" + String.format(Locale.ROOT, "%04d", i) + ".jpg"));
                        if (images[i] == null) {
                            release(layers);
                            release(images);
                            return null;
                        }
                        total += images[i].remaining();
                    }
                    layers.add(new Layer(name, object.get("width").getAsInt(), object.get("height").getAsInt(), boxes, images));
                }
                LOGGER.info("Menu scene: {} frames in {} layers, {} MB compressed, read in {} ms", frames, layers.size(),
                        String.format("%.1f", total / 1048576.0), Util.getMillis() - begin);
                return new Film(fps, frames, frames / fps, lamp.get(0).getAsInt(), lamp.get(1).getAsInt(), lamp.get(2).getAsInt(), puddle, layers);
            } catch (IOException | RuntimeException e) {
                LOGGER.error("Menu scene could not be read", e);
                release(layers);
                return null;
            }
        }

        private static void release(List<Layer> layers) {
            for (Layer layer : layers) {
                release(layer.images);
            }
        }

        private static void release(ByteBuffer[] images) {
            for (ByteBuffer image : images) {
                if (image != null) {
                    MemoryUtil.memFree(image);
                }
            }
        }
    }

    private static final class Layer {
        private final ResourceLocation[] ids = new ResourceLocation[2];
        private final DynamicTexture[] textures = new DynamicTexture[2];
        private static final int AHEAD = 3;
        private final int[] held = {-1, -1};
        private final Map<Integer, CompletableFuture<ByteBuffer>> decoding = new HashMap<>();
        private final String name;
        private final int width;
        private final int height;
        private final int[][] boxes;
        private final ByteBuffer[] images;

        private Layer(String name, int width, int height, int[][] boxes, ByteBuffer[] images) {
            this.name = name;
            this.width = width;
            this.height = height;
            this.boxes = boxes;
            this.images = images;
        }

        private void draw(GuiGraphics graphics, int frame, float blend, int frames) {
            int next = (frame + 1) % frames;
            int a = slot(frame);
            int b = slot(next);
            if (a < 0) {
                return;
            }
            blit(graphics, a, frame, 1.0F);
            if (b >= 0 && blend > 0.02F) {
                blit(graphics, b, next, blend);
            }
        }

        private void blit(GuiGraphics graphics, int slot, int frame, float alpha) {
            int[] box = boxes[frame];
            int w = Math.min(box[2], width);
            int h = Math.min(box[3], height);
            graphics.flush();
            graphics.setColor(alpha, alpha, alpha, 1.0F);
            RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.ZERO, GlStateManager.DestFactor.ONE_MINUS_SRC_COLOR,
                    GlStateManager.SourceFactor.ZERO, GlStateManager.DestFactor.ONE);
            graphics.blit(ids[slot], box[0], box[1], w, h, (float) width, 0.0F, w, h, width * 2, height);
            graphics.flush();
            RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE,
                    GlStateManager.SourceFactor.ZERO, GlStateManager.DestFactor.ONE);
            graphics.blit(ids[slot], box[0], box[1], w, h, 0.0F, 0.0F, w, h, width * 2, height);
            graphics.flush();
        }

        private int slot(int frame) {
            int slot = frame & 1;
            if (held[slot] == frame) {
                return slot;
            }
            if (textures[slot] == null) {
                textures[slot] = new DynamicTexture(width * 2, height, true);
                ids[slot] = DeadMeridian.id("dynamic/menu_" + name + "_" + slot);
                Minecraft.getInstance().getTextureManager().register(ids[slot], textures[slot]);
                textures[slot].setFilter(true, false);
            }
            CompletableFuture<ByteBuffer> future = decoding.remove(frame);
            ByteBuffer pixels = future != null ? future.join() : decode(frame);
            if (pixels == null) {
                return -1;
            }
            upload(textures[slot], MemoryUtil.memAddress(pixels), width * 2, height);
            STBImage.stbi_image_free(pixels);
            held[slot] = frame;
            prefetch(frame);
            return slot;
        }

        private void prefetch(int frame) {
            int frames = images.length;
            for (int ahead = 1; ahead <= AHEAD; ahead++) {
                int next = (frame + ahead) % frames;
                if (next != held[0] && next != held[1] && !decoding.containsKey(next)) {
                    decoding.put(next, CompletableFuture.supplyAsync(() -> decode(next), Util.backgroundExecutor()));
                }
            }
            decoding.entrySet().removeIf(entry -> {
                int distance = Math.floorMod(entry.getKey() - frame, frames);
                if (distance >= 1 && distance <= AHEAD) {
                    return false;
                }
                entry.getValue().thenAccept(buffer -> {
                    if (buffer != null) {
                        STBImage.stbi_image_free(buffer);
                    }
                });
                return true;
            });
        }

        private ByteBuffer decode(int frame) {
            try (MemoryStack stack = MemoryStack.stackPush()) {
                IntBuffer w = stack.mallocInt(1);
                IntBuffer h = stack.mallocInt(1);
                IntBuffer c = stack.mallocInt(1);
                ByteBuffer pixels = STBImage.stbi_load_from_memory(images[frame].duplicate(), w, h, c, 4);
                if (pixels == null) {
                    return null;
                }
                if (w.get(0) != width * 2 || h.get(0) != height) {
                    STBImage.stbi_image_free(pixels);
                    return null;
                }
                return pixels;
            }
        }
    }
}
