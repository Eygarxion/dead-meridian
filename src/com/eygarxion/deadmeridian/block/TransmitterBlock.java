package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.SiteBlocks;
import com.eygarxion.deadmeridian.world.AirdropConfig;
import com.eygarxion.deadmeridian.world.Airdrops;
import com.mojang.serialization.MapCodec;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Map;

public class TransmitterBlock extends HorizontalDirectionalBlock implements Usable {
    public static final BooleanProperty USED = BooleanProperty.create("used");
    private static final MapCodec<TransmitterBlock> CODEC = simpleCodec(TransmitterBlock::new);
    private static final VoxelShape SHAPE = Block.box(0.5, 0.0, 0.5, 15.5, 16.0, 15.5);

    public TransmitterBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(USED, false));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, USED);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level instanceof ServerLevel server) {
            call(state, server, pos, player);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    private static void call(BlockState state, ServerLevel level, BlockPos pos, Player player) {
        if (state.getValue(USED)) {
            tell(player, Component.translatable("message.deadmeridian.transmitter_used"), ChatFormatting.GRAY);
            return;
        }
        if (level.dimension() != Level.OVERWORLD) {
            tell(player, Component.translatable("message.deadmeridian.transmitter_wrong_place"), ChatFormatting.GRAY);
            return;
        }
        Map<Item, Integer> parts = AirdropConfig.parts();
        if (!player.hasInfiniteMaterials()) {
            MutableComponent needed = Component.empty();
            boolean missing = false;
            for (Map.Entry<Item, Integer> part : parts.entrySet()) {
                if (!needed.getSiblings().isEmpty()) {
                    needed.append(", ");
                }
                needed.append(Component.translatable("message.deadmeridian.transmitter_part", part.getValue(), part.getKey().getDescription()));
                missing |= player.getInventory().countItem(part.getKey()) < part.getValue();
            }
            if (missing) {
                tell(player, Component.translatable("message.deadmeridian.transmitter_parts", needed), ChatFormatting.YELLOW);
                level.playSound(null, pos, SoundEvents.DISPENSER_FAIL, SoundSource.BLOCKS, 0.7F, 0.7F);
                return;
            }
            parts.forEach((item, count) -> take(player.getInventory(), item, count));
        }
        level.setBlock(pos, state.setValue(USED, true), Block.UPDATE_ALL);
        level.playSound(null, pos, SiteBlocks.RADIO_CALL.get(), SoundSource.BLOCKS, 1.6F, 1.0F);
        Airdrops.call(level, pos, player);
        tell(player, Component.translatable("message.deadmeridian.transmitter_sent"), ChatFormatting.GREEN);
    }

    private static void take(Inventory inventory, Item item, int count) {
        for (int i = 0; i < inventory.getContainerSize() && count > 0; i++) {
            ItemStack stack = inventory.getItem(i);
            if (stack.is(item)) {
                int used = Math.min(count, stack.getCount());
                stack.shrink(used);
                count -= used;
            }
        }
        inventory.setChanged();
    }

    private static void tell(Player player, Component text, ChatFormatting color) {
        player.displayClientMessage(text.copy().withStyle(color), true);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (!state.getValue(USED) && random.nextInt(6) == 0) {
            level.addParticle(ParticleTypes.ELECTRIC_SPARK, pos.getX() + random.nextDouble(), pos.getY() + 0.3 + random.nextDouble() * 0.8,
                    pos.getZ() + random.nextDouble(), 0.0, 0.05, 0.0);
        }
    }
}
