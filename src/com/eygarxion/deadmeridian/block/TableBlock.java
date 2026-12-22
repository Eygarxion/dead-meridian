package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import java.util.Map;


public class TableBlock extends Block {
    private static final Direction[] SIDES = {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST};
    private final Map<BlockState, VoxelShape> shapes;

    public TableBlock(Properties properties, double topBottom, double topTop, boolean pedestal) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(BlockStateProperties.NORTH, false).setValue(BlockStateProperties.EAST, false)
                .setValue(BlockStateProperties.SOUTH, false).setValue(BlockStateProperties.WEST, false));
        VoxelShape top = Block.box(0, topBottom, 0, 16, topTop, 16);
        shapes = getShapeForEachState(state -> {
            boolean alone = true;
            VoxelShape shape = top;
            for (int i = 0; i < SIDES.length; i++) {
                Direction a = SIDES[i];
                Direction b = SIDES[(i + 3) % 4];
                alone &= !connected(state, a);
                if (!connected(state, a) && !connected(state, b)) {
                    shape = Shapes.or(shape, leg(a, b, topBottom));
                }
            }
            return pedestal && alone ? Shapes.or(top, Block.box(6.5, 0, 6.5, 9.5, topBottom, 9.5)) : shape;
        });
    }

    private static boolean connected(BlockState state, Direction side) {
        return state.getValue(property(side));
    }

    private static BooleanProperty property(Direction side) {
        return PipeBlock.PROPERTY_BY_DIRECTION.get(side);
    }

    private static VoxelShape leg(Direction a, Direction b, double height) {
        double x = a == Direction.EAST || b == Direction.EAST ? 13.5 : 1;
        double z = a == Direction.SOUTH || b == Direction.SOUTH ? 13.5 : 1;
        return Block.box(x, 0, z, x + 1.5, height, z + 1.5);
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(BlockStateProperties.NORTH, BlockStateProperties.EAST, BlockStateProperties.SOUTH, BlockStateProperties.WEST);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = defaultBlockState();
        for (Direction side : SIDES) {
            state = state.setValue(property(side), context.getLevel().getBlockState(context.getClickedPos().relative(side)).is(this));
        }
        return state;
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState neighbor, LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        return side.getAxis().isHorizontal() ? state.setValue(property(side), neighbor.is(this)) : state;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        BlockState rotated = state;
        for (Direction side : SIDES) {
            rotated = rotated.setValue(property(rotation.rotate(side)), connected(state, side));
        }
        return rotated;
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        BlockState mirrored = state;
        for (Direction side : SIDES) {
            mirrored = mirrored.setValue(property(mirror.mirror(side)), connected(state, side));
        }
        return mirrored;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes.get(state);
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }
}
