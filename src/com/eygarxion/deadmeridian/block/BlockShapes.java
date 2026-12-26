package com.eygarxion.deadmeridian.block;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.EnumMap;
import java.util.Map;

final class BlockShapes {
    private BlockShapes() {
    }

    static VoxelShape cell(double[][] boxes, double ox, double oy, double oz, Direction facing) {
        VoxelShape shape = Shapes.empty();
        for (double[] b : boxes) {
            double x1 = Math.max(b[0] - ox, 0);
            double y1 = Math.max(b[1] - oy, 0);
            double z1 = Math.max(b[2] - oz, 0);
            double x2 = Math.min(b[3] - ox, 16);
            double y2 = Math.min(b[4] - oy, 16);
            double z2 = Math.min(b[5] - oz, 16);
            if (x1 < x2 && y1 < y2 && z1 < z2) {
                shape = Shapes.or(shape, rotate(facing, x1, y1, z1, x2, y2, z2));
            }
        }
        return shape;
    }

    static VoxelShape rotate(Direction facing, double x1, double y1, double z1, double x2, double y2, double z2) {
        return switch (facing) {
            case EAST -> Block.box(16 - z2, y1, x1, 16 - z1, y2, x2);
            case SOUTH -> Block.box(16 - x2, y1, 16 - z2, 16 - x1, y2, 16 - z1);
            case WEST -> Block.box(z1, y1, 16 - x2, z2, y2, 16 - x1);
            default -> Block.box(x1, y1, z1, x2, y2, z2);
        };
    }

    static Map<Direction, VoxelShape> horizontal(double[]... boxes) {
        Map<Direction, VoxelShape> shapes = new EnumMap<>(Direction.class);
        for (Direction facing : Direction.Plane.HORIZONTAL) {
            VoxelShape shape = Shapes.empty();
            for (double[] b : boxes) {
                shape = Shapes.or(shape, rotate(facing, b[0], b[1], b[2], b[3], b[4], b[5]));
            }
            shapes.put(facing, shape);
        }
        return shapes;
    }
}
