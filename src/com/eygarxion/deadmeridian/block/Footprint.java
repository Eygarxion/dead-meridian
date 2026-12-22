package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.VoxelShape;


public final class Footprint {
    public final IntegerProperty part;
    private final int[][] cells;
    private final double[][] boxes;

    public Footprint(double[][] boxes, int[]... cells) {
        this.boxes = boxes;
        this.cells = cells;
        this.part = IntegerProperty.create("part", 0, cells.length - 1);
    }

    public int size() {
        return cells.length;
    }

    public BlockPos cell(BlockPos origin, Direction facing, int index) {
        int dx = cells[index][0];
        int dy = cells[index][1];
        int dz = cells[index][2];
        return switch (facing) {
            case EAST -> origin.offset(-dz, dy, dx);
            case SOUTH -> origin.offset(-dx, dy, -dz);
            case WEST -> origin.offset(dz, dy, -dx);
            default -> origin.offset(dx, dy, dz);
        };
    }

    public BlockPos origin(BlockPos pos, Direction facing, int index) {
        return pos.subtract(cell(BlockPos.ZERO, facing, index));
    }

    public VoxelShape shape(int index, Direction facing) {
        double ox = cells[index][0] * 16.0;
        double oy = cells[index][1] * 16.0;
        double oz = cells[index][2] * 16.0;
        return BlockShapes.cell(boxes, ox, oy, oz, facing);
    }
}
