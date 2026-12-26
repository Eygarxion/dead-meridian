package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

public class WallPanelBlock extends MultiDecorBlock {
    public WallPanelBlock(Properties properties, Footprint footprint) {
        super(properties, footprint, false);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        if (face.getAxis().isVertical()) {
            return null;
        }
        return fits(context, context.getClickedPos(), face) ? defaultBlockState().setValue(FACING, face) : null;
    }

    @Override
    protected boolean supported(BlockGetter level, BlockPos pos, Direction facing) {
        BlockPos behind = pos.relative(facing.getOpposite());
        return level.getBlockState(behind).isFaceSturdy(level, behind, facing);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level, BlockPos pos,
            BlockPos neighborPos) {
        Direction facing = state.getValue(FACING);
        if (direction == facing.getOpposite() && !supported(level, pos, facing)) {
            return Blocks.AIR.defaultBlockState();
        }
        return state;
    }
}
