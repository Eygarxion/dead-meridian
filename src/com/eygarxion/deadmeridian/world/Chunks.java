package com.eygarxion.deadmeridian.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public final class Chunks {
    private Chunks() {
    }

    public static boolean ready(Level level, BlockPos pos) {
        return ready(level, pos.getX() >> 4, pos.getZ() >> 4);
    }

    public static boolean ready(Level level, int chunkX, int chunkZ) {
        return level instanceof ServerLevel server ? server.getChunkSource().getChunkNow(chunkX, chunkZ) != null : level.hasChunk(chunkX, chunkZ);
    }

    public static boolean ready(Level level, BlockPos pos, int reach) {
        for (int x = pos.getX() - reach >> 4; x <= pos.getX() + reach >> 4; x++) {
            for (int z = pos.getZ() - reach >> 4; z <= pos.getZ() + reach >> 4; z++) {
                if (!ready(level, x, z)) {
                    return false;
                }
            }
        }
        return true;
    }

    public static boolean ready(Level level, Vec3 from, Vec3 to) {
        double run = to.x - from.x;
        int last = Mth.floor(Math.max(from.x, to.x) + 1.0) >> 4;
        for (int x = Mth.floor(Math.min(from.x, to.x) - 1.0) >> 4; x <= last; x++) {
            double enter = run == 0.0 ? 0.0 : Mth.clamp(((x << 4) - 1.0 - from.x) / run, 0.0, 1.0);
            double leave = run == 0.0 ? 1.0 : Mth.clamp(((x << 4) + 17.0 - from.x) / run, 0.0, 1.0);
            double a = Mth.lerp(enter, from.z, to.z);
            double b = Mth.lerp(leave, from.z, to.z);
            for (int z = Mth.floor(Math.min(a, b) - 1.0) >> 4; z <= Mth.floor(Math.max(a, b) + 1.0) >> 4; z++) {
                if (!ready(level, x, z)) {
                    return false;
                }
            }
        }
        return true;
    }
}
