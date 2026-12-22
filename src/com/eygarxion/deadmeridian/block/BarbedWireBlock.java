package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.Threat;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;


public class BarbedWireBlock extends HorizontalDirectionalBlock {
    public static final MapCodec<BarbedWireBlock> CODEC = simpleCodec(BarbedWireBlock::new);
    private static final VoxelShape SHAPE = Block.box(0, 0, 0, 16, 14, 16);
    private static final float DAMAGE = 1.5F;

    public BarbedWireBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity) {
        if (!(entity instanceof LivingEntity living) || living instanceof Player player && (player.isCreative() || player.isSpectator())) {
            return;
        }
        double grip = !level.isClientSide() && living instanceof Mob ? Threat.wire(living) : 1.0;
        living.makeStuckInBlock(state, new Vec3(0.55 / grip, 0.7, 0.55 / grip));
        if (!level.isClientSide() && living.tickCount % 20 == 0) {
            living.hurt(ModTags.damage(level, ModTags.BARBED_WIRE), (float) (DAMAGE * grip));
        }
    }

    @Override
    public PathType getBlockPathType(BlockState state, BlockGetter level, BlockPos pos, Mob mob) {
        return PathType.DAMAGE_OTHER;
    }

    @Override
    public PathType getAdjacentBlockPathType(BlockState state, BlockGetter level, BlockPos pos, Mob mob,
                                                                                  PathType original) {
        return original == PathType.OPEN ? PathType.DANGER_OTHER : original;
    }
}
