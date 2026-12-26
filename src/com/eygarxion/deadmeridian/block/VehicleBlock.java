package com.eygarxion.deadmeridian.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import java.util.Map;


public class VehicleBlock extends HorizontalDirectionalBlock implements EntityBlock, Usable {
    private static final ThreadLocal<VehicleType> PENDING = new ThreadLocal<>();
    private static boolean clearing;
    private final MapCodec<VehicleBlock> codec = MapCodec.unit(this);
    private final VehicleType type;
    private final Map<BlockState, VoxelShape> shapes;

    public VehicleBlock(Properties properties, VehicleType type) {
        super(remember(properties, type));
        this.type = type;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(type.part, type.origin()));
        shapes = getShapeForEachState(state -> type.shape(state.getValue(type.part), state.getValue(FACING)));
    }

    private static Properties remember(Properties properties, VehicleType type) {
        PENDING.set(type);
        return properties;
    }

    public VehicleType type() {
        return type;
    }

    public BlockState cellState(Direction facing, int index) {
        return defaultBlockState().setValue(FACING, facing).setValue(type.part, index);
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return codec;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        IntegerProperty part = PENDING.get().part;
        builder.add(FACING, part);
    }

    private BlockPos origin(BlockPos pos, BlockState state) {
        return type.originOf(pos, state.getValue(FACING), state.getValue(type.part));
    }

    public int fuel(Level level, BlockPos pos, BlockState state) {
        return level.getBlockEntity(origin(pos, state)) instanceof VehicleStorage storage ? storage.fuel() : 0;
    }

    public void drain(Level level, BlockPos pos, BlockState state, int amount) {
        if (level.getBlockEntity(origin(pos, state)) instanceof VehicleStorage storage) {
            storage.drain(amount);
        }
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state);
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }

    @Override
    public boolean usable(BlockState state) {
        return type.storage && type.opensStorage(state.getValue(type.part));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!usable(state)) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide && level.getBlockEntity(origin(pos, state)) instanceof VehicleStorage storage) {
            player.openMenu(storage);
            level.playSound(null, pos, SoundEvents.IRON_TRAPDOOR_OPEN, SoundSource.BLOCKS, 0.8F, 0.7F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.is(newState.getBlock())) {
            if (level.getBlockEntity(pos) instanceof VehicleStorage storage) {
                Containers.dropContents(level, pos, storage);
            }
            if (!clearing && !level.isClientSide) {
                clearing = true;
                Direction facing = state.getValue(FACING);
                BlockPos origin = origin(pos, state);
                for (int i = 0; i < type.cells(); i++) {
                    BlockPos at = type.cell(origin, facing, i);
                    BlockState other = level.getBlockState(at);
                    if (!at.equals(pos) && other.is(this) && other.getValue(FACING) == facing && other.getValue(type.part) == i) {
                        level.levelEvent(2001, at, getId(other));
                        level.setBlock(at, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                    }
                }
                clearing = false;
            }
        }
        super.onRemove(state, level, pos, newState, moved);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return type.storage && state.getValue(type.part) == type.origin() ? new VehicleStorage(pos, state) : null;
    }
}
