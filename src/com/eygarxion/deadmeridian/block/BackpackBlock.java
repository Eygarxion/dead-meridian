package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

public class BackpackBlock extends DecorBlock implements StorageHolder, Usable {
    public BackpackBlock(Properties properties, double[]... boxes) {
        super(properties, false, boxes);
    }

    @Override
    public int rows() {
        return 1;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return open(level, pos, pos, player, SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.8F, 1.0F);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        markPlaced(level, pos);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean moved) {
        spill(level, pos, state, newState);
        super.onRemove(state, level, pos, newState, moved);
    }
}
