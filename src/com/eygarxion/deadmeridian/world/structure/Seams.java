package com.eygarxion.deadmeridian.world.structure;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.block.state.properties.WallSide;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import java.util.List;


public final class Seams {
    private static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

    private Seams() {
    }

    public static void mend(WorldGenLevel level, BoundingBox chunkBox, List<StructurePiece> pieces) {
        if (pieces.size() < 2) {
            return;
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        BlockPos.MutableBlockPos next = new BlockPos.MutableBlockPos();
        for (StructurePiece piece : pieces) {
            BoundingBox box = piece.getBoundingBox();
            if (!box.intersects(chunkBox)) {
                continue;
            }
            int y0 = Math.max(box.minY(), level.getMinBuildHeight());
            int y1 = Math.min(box.maxY(), level.getMaxBuildHeight() - 1);
            for (Direction side : Direction.Plane.HORIZONTAL) {
                boolean alongX = side.getAxis() == Direction.Axis.Z;
                int fixed = switch (side) {
                    case WEST -> box.minX();
                    case EAST -> box.maxX();
                    case NORTH -> box.minZ();
                    default -> box.maxZ();
                };
                int from = alongX ? Math.max(box.minX(), chunkBox.minX()) : Math.max(box.minZ(), chunkBox.minZ());
                int to = alongX ? Math.min(box.maxX(), chunkBox.maxX()) : Math.min(box.maxZ(), chunkBox.maxZ());
                if (alongX ? fixed < chunkBox.minZ() || fixed > chunkBox.maxZ() : fixed < chunkBox.minX() || fixed > chunkBox.maxX()) {
                    continue;
                }
                for (int along = from; along <= to; along++) {
                    for (int y = y0; y <= y1; y++) {
                        pos.set(alongX ? along : fixed, y, alongX ? fixed : along);
                        next.setWithOffset(pos, side);
                        BlockState here = level.getBlockState(pos);
                        BlockState there = level.getBlockState(next);
                        if (joins(here)) {
                            join(level, pos, here, side, there, next);
                        }
                        if (joins(there)) {
                            join(level, next, there, side.getOpposite(), level.getBlockState(pos), pos);
                        }
                    }
                }
            }
        }
    }

    private static boolean joins(BlockState state) {
        return state.getBlock() instanceof CrossCollisionBlock || state.getBlock() instanceof WallBlock;
    }

    private static void join(WorldGenLevel level, BlockPos pos, BlockState state, Direction side, BlockState other, BlockPos otherPos) {
        BlockState shaped = state.updateShape(side, other, level, pos, otherPos);
        if (shaped.getBlock() != state.getBlock()) {
            return;
        }
        BlockState result = state;
        if (state.getBlock() instanceof WallBlock) {
            EnumProperty<WallSide> property = wallSide(side);
            if ((state.getValue(property) == WallSide.NONE) != (shaped.getValue(property) == WallSide.NONE)) {
                result = state.setValue(property, shaped.getValue(property));
            }
        } else {
            Property<Boolean> property = PipeBlock.PROPERTY_BY_DIRECTION.get(side);
            result = state.setValue(property, shaped.getValue(property));
        }
        if (result != state) {
            level.setBlock(pos, result, FLAGS);
        }
    }

    private static EnumProperty<WallSide> wallSide(Direction side) {
        return switch (side) {
            case NORTH -> WallBlock.NORTH_WALL;
            case SOUTH -> WallBlock.SOUTH_WALL;
            case WEST -> WallBlock.WEST_WALL;
            default -> WallBlock.EAST_WALL;
        };
    }
}
