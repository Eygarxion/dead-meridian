package com.eygarxion.deadmeridian.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import java.util.Map;


public class MultiDecorBlock extends HorizontalDirectionalBlock implements Usable {
    private static final ThreadLocal<Footprint> PENDING = new ThreadLocal<>();
    private static boolean clearing;
    private final MapCodec<MultiDecorBlock> codec = MapCodec.unit(this);
    protected final Footprint footprint;
    private final boolean solid;
    private final Map<BlockState, VoxelShape> shapes;

    public MultiDecorBlock(Properties properties, Footprint footprint, boolean solid) {
        super(remember(properties, footprint));
        this.footprint = footprint;
        this.solid = solid;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(footprint.part, 0));
        shapes = getShapeForEachState(state -> footprint.shape(state.getValue(footprint.part), state.getValue(FACING)));
    }

    private static Properties remember(Properties properties, Footprint footprint) {
        PENDING.set(footprint);
        return properties;
    }

    public Footprint footprint() {
        return footprint;
    }

    public boolean isOrigin(BlockState state) {
        return state.getValue(footprint.part) == 0;
    }

    public BlockPos originOf(BlockPos pos, BlockState state) {
        return footprint.origin(pos, state.getValue(FACING), state.getValue(footprint.part));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return codec;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, PENDING.get().part);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection().getOpposite();
        return fits(context, context.getClickedPos(), facing) ? defaultBlockState().setValue(FACING, facing) : null;
    }

    protected boolean fits(BlockPlaceContext context, BlockPos origin, Direction facing) {
        Level level = context.getLevel();
        for (int i = 0; i < footprint.size(); i++) {
            BlockPos at = footprint.cell(origin, facing, i);
            if (!level.isInWorldBounds(at) || !level.getBlockState(at).canBeReplaced(context) || !supported(level, at, facing)) {
                return false;
            }
        }
        return true;
    }

    protected boolean supported(BlockGetter level, BlockPos pos, Direction facing) {
        return true;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        Direction facing = state.getValue(FACING);
        for (int i = 1; i < footprint.size(); i++) {
            level.setBlock(footprint.cell(pos, facing, i), state.setValue(footprint.part, i), Block.UPDATE_ALL);
        }
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.is(newState.getBlock()) && !clearing && !level.isClientSide) {
            clearing = true;
            Direction facing = state.getValue(FACING);
            BlockPos origin = originOf(pos, state);
            for (int i = 0; i < footprint.size(); i++) {
                BlockPos at = footprint.cell(origin, facing, i);
                BlockState other = level.getBlockState(at);
                if (!at.equals(pos) && other.is(this) && other.getValue(FACING) == facing && other.getValue(footprint.part) == i) {
                    level.levelEvent(2001, at, getId(other));
                    level.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                }
            }
            clearing = false;
        }
        super.onRemove(state, level, pos, newState, moved);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state);
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return solid ? shapes.get(state) : Shapes.empty();
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return !solid;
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
        return Sleepable.is(state) ? Sleepable.use(level, originOf(pos, state), player) : super.useWithoutItem(state, level, pos, player, hit);
    }
}
