package com.eygarxion.deadmeridian.compat;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.logging.LogUtils;
import net.neoforged.fml.ModList;
import org.lwjgl.system.MemoryStack;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.Logger;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.lang.reflect.Method;
import java.util.List;

public final class SodiumVertices {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final VertexFormat FORMAT = DefaultVertexFormat.NEW_ENTITY;
    private static final int SIZE = FORMAT.getVertexSize();
    private static final int ROOM = 128;
    private static final List<String> NAMES = List.of("sodium$push", "push");

    private static MethodHandle find;
    private static MethodHandle push;
    private static long memory;

    private Object target;
    private int count;

    static {
        if (ModList.get().isLoaded("sodium")) {
            try {
                Class<?> writer = Class.forName("net.caffeinemc.mods.sodium.api.vertex.buffer.VertexBufferWriter");
                MethodHandles.Lookup lookup = MethodHandles.publicLookup();
                find = lookup.findStatic(writer, "tryOf", MethodType.methodType(writer, VertexConsumer.class))
                        .asType(MethodType.methodType(Object.class, VertexConsumer.class));
                for (Method method : writer.getMethods()) {
                    if (NAMES.contains(method.getName())) {
                        push = lookup.unreflect(method)
                                .asType(MethodType.methodType(void.class, Object.class, MemoryStack.class, long.class, int.class, VertexFormat.class));
                    }
                }
                memory = push == null ? 0L : MemoryUtil.nmemAlloc((long) ROOM * SIZE);
            } catch (ReflectiveOperationException e) {
                LOGGER.info("Unknown vertex writer in this Sodium version, drawing mobs vertex by vertex", e);
            }
        }
    }

    public boolean open(VertexConsumer out) {
        count = 0;
        target = null;
        if (memory != 0L) {
            try {
                target = (Object) find.invokeExact(out);
            } catch (Throwable e) {
                throw new IllegalStateException(e);
            }
        }
        return target != null;
    }

    public void add(float x, float y, float z, int abgr, float u, float v, int overlay, int light, int normal) {
        long at = memory + (long) count * SIZE;
        MemoryUtil.memPutFloat(at, x);
        MemoryUtil.memPutFloat(at + 4, y);
        MemoryUtil.memPutFloat(at + 8, z);
        MemoryUtil.memPutInt(at + 12, abgr);
        MemoryUtil.memPutFloat(at + 16, u);
        MemoryUtil.memPutFloat(at + 20, v);
        MemoryUtil.memPutInt(at + 24, overlay);
        MemoryUtil.memPutInt(at + 28, light);
        MemoryUtil.memPutInt(at + 32, normal);
        if (++count == ROOM) {
            flush();
        }
    }

    public void close() {
        flush();
        target = null;
    }

    private void flush() {
        if (count == 0) {
            return;
        }
        try (MemoryStack stack = MemoryStack.stackPush()) {
            push.invokeExact(target, stack, memory, count, FORMAT);
        } catch (Throwable e) {
            throw new IllegalStateException(e);
        }
        count = 0;
    }
}
