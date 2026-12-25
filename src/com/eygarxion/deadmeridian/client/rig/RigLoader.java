package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.logging.LogUtils;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Mth;

/** Puts a rig together from its geometry, its clips and its textures, with every reload of the resources. */
final class RigLoader {
    private interface Parser<R> {
        R read(InputStream in) throws IOException;
    }

    private RigLoader() {
    }

    static ResourceLocation texture(String name) {
        return DeadMeridian.id("textures/entity/" + name + ".png");
    }

    static Rig load(ResourceManager manager, String name) {
        try (NativeImage base = open(manager, texture(name), NativeImage::read);
             NativeImage glow = open(manager, texture(name + "_glow"), NativeImage::read)) {
            return make(manager, name, bones(manager, name, base, glow));
        }
    }

    /** A body that gets its skin later. Nobody knows yet where that one has holes, so every face counts as if it had some. */
    static Rig bare(ResourceManager manager, String name, String clips) {
        return make(manager, clips, bones(manager, name, null, null));
    }

    static Skeleton bones(ResourceManager manager, String name, ResourceLocation texture) {
        try (NativeImage base = open(manager, texture, NativeImage::read)) {
            return bones(manager, name, base, null);
        }
    }

    private static Skeleton bones(ResourceManager manager, String name, NativeImage base, NativeImage glow) {
        return open(manager, DeadMeridian.id("rigs/" + name + ".geo.json"), in -> new Skeleton(json(in), new Skeleton.Pixels() {
            @Override
            public boolean holes(float u0, float v0, float u1, float v1) {
                return base == null || any(base, u0, v0, u1, v1, false);
            }

            @Override
            public boolean glows(float u0, float v0, float u1, float v1) {
                return glow != null && any(glow, u0, v0, u1, v1, true);
            }
        }));
    }

    private static Rig make(ResourceManager manager, String name, Skeleton bones) {
        return Rigs.make(name, bones, open(manager, DeadMeridian.id("rigs/" + name + ".clips.json"), in -> Clip.read(json(in), bones)));
    }

    /** Takes the topmost version of a file that can be read. A broken resource pack should not keep the game from starting. */
    private static <R> R open(ResourceManager manager, ResourceLocation file, Parser<R> parser) {
        List<Resource> versions = manager.getResourceStack(file);
        for (int i = versions.size() - 1; i >= 0; i--) {
            try (InputStream in = versions.get(i).open()) {
                return parser.read(in);
            } catch (IOException | RuntimeException e) {
                LogUtils.getLogger().warn("Cannot use {} from {}", file, versions.get(i).sourcePackId(), e);
            }
        }
        throw new IllegalStateException("No usable " + file);
    }

    private static JsonObject json(InputStream in) {
        return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
    }

    /** Looks for a pixel that lights up, or for one that is not solid. */
    private static boolean any(NativeImage image, float u0, float v0, float u1, float v1, boolean lit) {
        int x0 = Mth.clamp(Mth.floor(Math.min(u0, u1) * image.getWidth() + 0.01F), 0, image.getWidth() - 1);
        int y0 = Mth.clamp(Mth.floor(Math.min(v0, v1) * image.getHeight() + 0.01F), 0, image.getHeight() - 1);
        int x1 = Mth.clamp(Mth.ceil(Math.max(u0, u1) * image.getWidth() - 0.01F), x0 + 1, image.getWidth());
        int y1 = Mth.clamp(Mth.ceil(Math.max(v0, v1) * image.getHeight() - 0.01F), y0 + 1, image.getHeight());
        for (int y = y0; y < y1; y++) {
            for (int x = x0; x < x1; x++) {
                int alpha = image.getPixelRGBA(x, y) >>> 24;
                if (lit ? alpha > 0 : alpha < 255) {
                    return true;
                }
            }
        }
        return false;
    }
}
