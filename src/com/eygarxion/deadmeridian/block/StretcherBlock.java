package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;

public class StretcherBlock extends DecorBlock implements Usable {
    public StretcherBlock(Properties properties) {
        this(properties, new double[]{2, 0, 0, 14, 12.5, 16});
    }

    public StretcherBlock(Properties properties, double[] shape) {
        super(properties, true, shape);
        registerDefaultState(defaultBlockState().setValue(BlockStateProperties.BED_PART, BedPart.FOOT));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(BlockStateProperties.BED_PART);
    }

    private static Direction towardOther(BlockState state) {
        Direction facing = state.getValue(FACING);
        return state.getValue(BlockStateProperties.BED_PART) == BedPart.FOOT ? facing : facing.getOpposite();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection();
        BlockPos head = context.getClickedPos().relative(facing);
        Level level = context.getLevel();
        if (!level.getBlockState(head).canBeReplaced(context) || !level.getWorldBorder().isWithinBounds(head)) {
            return null;
        }
        return defaultBlockState().setValue(FACING, facing);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        if (!level.isClientSide) {
            BlockPos head = pos.relative(state.getValue(FACING));
            level.setBlock(head, state.setValue(BlockStateProperties.BED_PART, BedPart.HEAD), 3);
            level.blockUpdated(pos, Blocks.AIR);
            state.updateNeighbourShapes(level, pos, 3);
        }
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighborState, LevelAccessor level, BlockPos pos,
            BlockPos neighborPos) {
        if (direction == towardOther(state)) {
            boolean paired = neighborState.is(this)
                    && neighborState.getValue(BlockStateProperties.BED_PART) != state.getValue(BlockStateProperties.BED_PART);
            return paired ? state : Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighborState, level, pos, neighborPos);
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide && player.isCreative() && state.getValue(BlockStateProperties.BED_PART) == BedPart.FOOT) {
            BlockPos head = pos.relative(towardOther(state));
            BlockState other = level.getBlockState(head);
            if (other.is(this) && other.getValue(BlockStateProperties.BED_PART) == BedPart.HEAD) {
                level.setBlock(head, Blocks.AIR.defaultBlockState(), 35);
                level.levelEvent(player, 2001, head, Block.getId(other));
            }
        }
        return super.playerWillDestroy(level, pos, state, player);
    }

    private static BlockPos head(BlockPos pos, BlockState state) {
        return state.getValue(BlockStateProperties.BED_PART) == BedPart.HEAD ? pos : pos.relative(state.getValue(FACING));
    }

    @Override
    public void setBedOccupied(BlockState state, Level level, BlockPos pos, LivingEntity sleeper, boolean occupied) {
        if (state.hasProperty(BedBlock.OCCUPIED)) {
            super.setBedOccupied(state, level, pos, sleeper, occupied);
        }
    }

    @Override
    public boolean isBed(BlockState state, BlockGetter level, BlockPos pos, LivingEntity sleeper) {
        return Sleepable.is(state);
    }

    @Override
    public boolean usable(BlockState state) {
        return Sleepable.is(state);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return Sleepable.is(state) ? Sleepable.use(level, head(pos, state), player) : super.useWithoutItem(state, level, pos, player, hit);
    }
}
