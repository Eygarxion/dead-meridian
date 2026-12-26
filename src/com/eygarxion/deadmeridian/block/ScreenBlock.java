package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.power.Power;
import com.eygarxion.deadmeridian.power.Powered;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;


public class ScreenBlock extends DecorBlock implements Powered, Usable {
    public ScreenBlock(Properties properties, double[]... boxes) {
        super(properties, true, boxes);
        registerDefaultState(defaultBlockState().setValue(BlockStateProperties.LIT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(BlockStateProperties.LIT);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            Power.toggle(state, level, pos, player);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
