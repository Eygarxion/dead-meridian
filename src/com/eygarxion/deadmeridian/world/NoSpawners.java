package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunk;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.level.ChunkEvent;
import net.neoforged.neoforge.event.level.LevelEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.ArrayDeque;
import java.util.Map;
import java.util.WeakHashMap;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID)
public final class NoSpawners {
    private static final int PER_TICK = 64;
    private static final Map<ServerLevel, ArrayDeque<BlockPos>> PENDING = new WeakHashMap<>();

    private NoSpawners() {
    }

    private static boolean spawner(BlockState state) {
        return state.is(Blocks.SPAWNER) || state.is(Blocks.TRIAL_SPAWNER);
    }

    @SubscribeEvent
    public static void onChunkLoad(ChunkEvent.Load event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !(event.getChunk() instanceof LevelChunk)) {
            return;
        }
        ChunkAccess chunk = event.getChunk();
        for (BlockPos pos : chunk.getBlockEntitiesPos()) {
            if (spawner(chunk.getBlockState(pos))) {
                synchronized (PENDING) {
                    PENDING.computeIfAbsent(level, key -> new ArrayDeque<>()).add(pos.immutable());
                }
            }
        }
    }

    @SubscribeEvent
    public static void onTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level)) {
            return;
        }
        ArrayDeque<BlockPos> queue;
        synchronized (PENDING) {
            queue = PENDING.get(level);
        }
        if (queue == null) {
            return;
        }
        for (int i = 0; i < PER_TICK; i++) {
            BlockPos pos;
            synchronized (PENDING) {
                pos = queue.poll();
            }
            if (pos == null) {
                return;
            }
            if (level.isLoaded(pos) && spawner(level.getBlockState(pos))) {
                level.getBlockEntity(pos);
                level.removeBlockEntity(pos);
                level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
            }
        }
    }

    @SubscribeEvent
    public static void onUnload(LevelEvent.Unload event) {
        synchronized (PENDING) {
            PENDING.remove(event.getLevel());
        }
    }
}
