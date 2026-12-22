package com.eygarxion.deadmeridian.entity.goal;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;


public final class Footing {
    private static final double[][] NEARBY = {{0.0, 0.0}, {2.0, 0.0}, {-2.0, 0.0}, {0.0, 2.0}, {0.0, -2.0}};

    private Footing() {
    }

    public static Vec3 find(ServerLevel level, EntityType<?> type, double x, double y, double z, int reach) {
        for (double[] shift : NEARBY) {
            Vec3 spot = column(level, type, x + shift[0], y, z + shift[1], reach);
            if (spot != null) {
                return spot;
            }
        }
        return null;
    }

    private static Vec3 column(ServerLevel level, EntityType<?> type, double x, double y, double z, int reach) {
        int base = Mth.floor(y);
        for (int step = 0; step <= reach; step++) {
            for (int sign = 1; sign >= -1; sign -= 2) {
                if (step == 0 && sign < 0) {
                    continue;
                }
                BlockPos pos = BlockPos.containing(x, base + step * sign, z);
                VoxelShape here = level.getBlockState(pos).getCollisionShape(level, pos);
                double lift = here.isEmpty() ? 0.0 : here.max(Direction.Axis.Y);
                boolean floor = here.isEmpty() ? level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP) : lift <= 0.5;
                if (floor && level.noCollision(type.getSpawnAABB(x, pos.getY() + lift, z))) {
                    return new Vec3(x, pos.getY() + lift, z);
                }
            }
        }
        return null;
    }
}
