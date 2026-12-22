package com.eygarxion.deadmeridian.world.structure;

import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.NoiseColumn;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import java.util.Collections;
import java.util.Map;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentHashMap;


public final class TerrainCache {
    public static final int WET = Integer.MIN_VALUE;
    private static final int LIMIT = 600_000;
    private static final int STEPS = 4;
    private static final double FALL = -1.0 / 128.0;
    private static final int LIFT = 1;
    private static final Map<ChunkGenerator, Map<Long, Long>> ROUGH = Collections.synchronizedMap(new WeakHashMap<>());
    private static final Map<ChunkGenerator, Map<Long, Long>> EXACT = Collections.synchronizedMap(new WeakHashMap<>());

    private TerrainCache() {
    }

    public static int top(ChunkGenerator generator, int x, int z, LevelHeightAccessor heights, RandomState random) {
        return (int) (rough(generator, x, z, heights, random) >> 1);
    }

    public static int dry(ChunkGenerator generator, int x, int z, LevelHeightAccessor heights, RandomState random) {
        return land(rough(generator, x, z, heights, random), generator);
    }

    public static int exactTop(ChunkGenerator generator, int x, int z, LevelHeightAccessor heights, RandomState random) {
        return (int) (exact(generator, x, z, heights, random) >> 1);
    }

    public static int exactDry(ChunkGenerator generator, int x, int z, LevelHeightAccessor heights, RandomState random) {
        return land(exact(generator, x, z, heights, random), generator);
    }

    private static int land(long sample, ChunkGenerator generator) {
        int top = (int) (sample >> 1);
        return (sample & 1) != 0 || top <= generator.getSeaLevel() ? WET : top;
    }

    private static long rough(ChunkGenerator generator, int x, int z, LevelHeightAccessor heights, RandomState random) {
        if (!(generator instanceof NoiseBasedChunkGenerator)) {
            return exact(generator, x, z, heights, random);
        }
        Map<Long, Long> cache = ROUGH.computeIfAbsent(generator, g -> new ConcurrentHashMap<>());
        long key = key(x, z);
        Long cached = cache.get(key);
        if (cached != null) {
            return cached;
        }
        int sea = generator.getSeaLevel();
        int ground = Math.max(heights.getMinBuildHeight(), Math.min(heights.getMaxBuildHeight() - 1, guess(random, x, z, sea))) + LIFT;
        long value = ground <= sea ? (long) sea << 1 | 1 : (long) ground << 1;
        keep(cache, key, value);
        return value;
    }

    private static int guess(RandomState random, int x, int z, int sea) {
        DensityFunction depth = random.router().depth();
        double y = sea;
        double value = depth.compute(new DensityFunction.SinglePointContext(x, sea, z));
        double slope = FALL;
        for (int i = 0; i < STEPS; i++) {
            int next = (int) Math.round(Math.max(-64.0, Math.min(320.0, y - value / slope)));
            if (next == (int) y) {
                break;
            }
            double fresh = depth.compute(new DensityFunction.SinglePointContext(x, next, z));
            double steep = (fresh - value) / (next - y);
            if (steep < -1.0E-4) {
                slope = steep;
            }
            y = next;
            value = fresh;
        }
        return (int) y;
    }

    private static long exact(ChunkGenerator generator, int x, int z, LevelHeightAccessor heights, RandomState random) {
        Map<Long, Long> cache = EXACT.computeIfAbsent(generator, g -> new ConcurrentHashMap<>());
        long key = key(x, z);
        Long cached = cache.get(key);
        if (cached != null) {
            return cached;
        }
        NoiseColumn column = generator.getBaseColumn(x, z, heights, random);
        long value = (long) heights.getMinBuildHeight() << 1;
        for (int y = heights.getMaxBuildHeight() - 1; y > heights.getMinBuildHeight(); y--) {
            BlockState state = column.getBlock(y);
            if (!state.isAir()) {
                value = ((long) (y + 1) << 1) | (state.getFluidState().isEmpty() ? 0 : 1);
                break;
            }
        }
        keep(cache, key, value);
        return value;
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xFFFFFFFFL);
    }

    private static void keep(Map<Long, Long> cache, long key, long value) {
        if (cache.size() > LIMIT) {
            cache.clear();
        }
        cache.put(key, value);
    }
}
