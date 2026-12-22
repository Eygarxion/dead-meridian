package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.entity.Wheelchair;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;


public class WheelchairBlock extends SeatBlock {
    public WheelchairBlock(BlockBehaviour.Properties properties, double seatHeight, double[]... boxes) {
        super(properties, seatHeight, boxes);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player.isPassenger() || player.isSecondaryUseActive()) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide) {
            Wheelchair chair = new Wheelchair(level, pos, state.getValue(FACING));
            level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            level.addFreshEntity(chair);
            player.startRiding(chair);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
