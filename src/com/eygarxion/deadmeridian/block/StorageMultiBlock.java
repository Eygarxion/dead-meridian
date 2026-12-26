package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

public class StorageMultiBlock extends MultiDecorBlock implements StorageHolder {
    private final int rows;
    private final SoundEvent openSound;

    public StorageMultiBlock(Properties properties, Footprint footprint, int rows, SoundEvent openSound) {
        super(properties, footprint, true);
        this.rows = rows;
        this.openSound = openSound;
    }

    @Override
    public int rows() {
        return rows;
    }

    @Override
    public boolean usable(BlockState state) {
        return true;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return open(level, originOf(pos, state), pos, player, openSound, 0.8F, 0.9F);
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
