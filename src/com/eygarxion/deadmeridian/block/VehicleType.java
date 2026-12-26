package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public enum VehicleType {
    SEDAN(2, 2, 3, true, new double[][]{{2, 2, 0.5, 30, 13, 47.5}, {3, 13, 16, 29, 22, 42}}),
    SUV(2, 2, 4, true, new double[][]{{1.5, 3, 0, 30.5, 16.6, 63.5}, {2, 16.6, 19, 30, 29, 63}}),
    OFFROAD(2, 2, 4, true, new double[][]{{1.5, 3, 0, 30.5, 16.6, 58}, {2, 16.6, 19, 30, 28.6, 52}}),
    SUV_FLIPPED(2, 2, 4, true, new double[][]{{1.5, 13.4, 0, 30.5, 27, 63.5}, {2, 0, 19, 30, 13.4, 63}}),
    VAN(2, 3, 5, true, new double[][]{{2, 3, 0, 30, 17.6, 24}, {2, 17.6, 12, 30, 31, 24}, {1, 4.5, 23, 31, 42, 80}}),
    TRUCK(3, 3, 4, true, new double[][]{{4, 3, 0, 44, 48, 28}, {3, 2, 28, 45, 15, 60}}),
    MILITARY_TRUCK(3, 3, 7, true, new double[][]{{3, 2, 0, 45, 17, 111}, {6, 17, 2, 42, 44, 38}, {5, 17, 40, 43, 46.5, 111}}),
    LOADER(3, 3, 6, false, new double[][]{{2, 0, 0, 46, 21, 13}, {2, 0, 20, 46, 33, 96}, {10, 33, 35, 38, 46, 59}}),
    HELICOPTER(3, 3, 8, true, new double[][]{{7, 4, 6, 41, 35, 72}, {20, 20, 72, 28, 30, 122}, {4, 0, 14, 44, 2, 70}}),
    SCHOOL_BUS(3, 3, 10, false, bus(20, new double[][]{{22, 35}}, 42, false)),
    CITY_BUS(3, 3, 10, false, bus(1, new double[][]{{4, 18}, {86, 102}}, 31, true)),
    PRISON_BUS(3, 3, 10, false, cage(bus(1, new double[][]{{4, 18}}, 31, false)));

    public final int width;
    public final int height;
    public final int length;
    public final boolean storage;
    public final IntegerProperty part;
    private final double[][] boxes;

    VehicleType(int width, int height, int length, boolean storage, double[][] boxes) {
        this.width = width;
        this.height = height;
        this.length = length;
        this.storage = storage;
        this.boxes = boxes;
        this.part = IntegerProperty.create("part", 0, cells() - 1);
    }

    private static double[][] bus(double front, double[][] doors, double firstRow, boolean rearDoor) {
        List<double[]> boxes = new ArrayList<>();
        boxes.add(new double[]{3, 0, front, 45, 8, 160});
        boxes.add(new double[]{3, 44, front, 45, 46, 160});
        boxes.add(new double[]{3, 8, front, 4.5, 44, 160});
        boxes.add(new double[]{3, 8, 158.5, 45, 44, 160});
        boxes.add(new double[]{3, 8, front, 45, 44, front + 2});
        if (front > 1) {
            boxes.add(new double[]{9, 0, 0, 39, 27, front});
        }
        double z = front;
        for (double[] door : doors) {
            boxes.add(new double[]{43.5, 8, z, 45, 44, door[0]});
            boxes.add(new double[]{43.5, 38, door[0], 45, 44, door[1]});
            z = door[1];
        }
        boxes.add(new double[]{43.5, 8, z, 45, 44, 160});
        for (double row = firstRow; row < 146; row += 11) {
            boxes.add(new double[]{5, 8, row, 19, 12, row + 6});
            if (!rearDoor || row < 84 || row > 104) {
                boxes.add(new double[]{29, 8, row, 43, 12, row + 6});
            }
        }
        return boxes.toArray(new double[0][]);
    }

    private static double[][] cage(double[][] boxes) {
        double[][] out = Arrays.copyOf(boxes, boxes.length + 2);
        out[boxes.length] = new double[]{4.5, 8, 25, 20, 44, 25.6};
        out[boxes.length + 1] = new double[]{28, 8, 25, 43.5, 44, 25.6};
        return out;
    }

    public int cells() {
        return width * height * length;
    }

    public int origin() {
        return (width - 1) / 2;
    }

    public boolean opensStorage(int index) {
        int row = index / (width * height);
        return this == HELICOPTER ? row >= 1 && row <= 3 : row == length - 1;
    }

    public BlockPos cell(BlockPos origin, Direction facing, int index) {
        int dx = index % width - origin();
        int dy = index / width % height;
        int dz = index / (width * height);
        return switch (facing) {
            case EAST -> origin.offset(-dz, dy, dx);
            case SOUTH -> origin.offset(-dx, dy, -dz);
            case WEST -> origin.offset(dz, dy, -dx);
            default -> origin.offset(dx, dy, dz);
        };
    }

    public BlockPos originOf(BlockPos pos, Direction facing, int index) {
        BlockPos offset = cell(BlockPos.ZERO, facing, index);
        return pos.subtract(offset);
    }

    public VoxelShape shape(int index, Direction facing) {
        double ox = index % width * 16.0;
        double oy = index / width % height * 16.0;
        double oz = index / (width * height) * 16.0;
        return BlockShapes.cell(boxes, ox, oy, oz, facing);
    }
}
