package com.eygarxion.deadmeridian.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;


public class PipeBlock extends RotatedPillarBlock {
    private static final VoxelShape X = Block.box(0, 4, 4, 16, 12, 12);
    private static final VoxelShape Y = Block.box(4, 0, 4, 12, 16, 12);
    private static final VoxelShape Z = Block.box(4, 4, 0, 12, 12, 16);
    private final MapCodec<PipeBlock> codec = MapCodec.unit(this);

    public PipeBlock(Properties properties) {
        super(properties);
    }

    @Override
    public MapCodec<? extends RotatedPillarBlock> codec() {
        return codec;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(AXIS)) {
            case X -> X;
            case Y -> Y;
            case Z -> Z;
        };
    }
}
