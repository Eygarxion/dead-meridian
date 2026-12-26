package com.eygarxion.deadmeridian.block;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

public interface StorageHolder extends EntityBlock {
    int rows();

    default InteractionResult open(Level level, BlockPos storageAt, BlockPos pos, Player player, SoundEvent sound, float volume, float pitch) {
        if (!level.isClientSide && level.getBlockEntity(storageAt) instanceof DecorStorage storage) {
            player.openMenu(storage);
            level.playSound(null, pos, sound, SoundSource.BLOCKS, volume, pitch);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    default void markPlaced(Level level, BlockPos storageAt) {
        if (level.getBlockEntity(storageAt) instanceof DecorStorage storage) {
            storage.markPlaced();
        }
    }

    default void spill(Level level, BlockPos pos, BlockState state, BlockState newState) {
        if (!state.is(newState.getBlock()) && level.getBlockEntity(pos) instanceof DecorStorage storage) {
            Containers.dropContents(level, pos, storage);
        }
    }

    @Override
    default BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new DecorStorage(pos, state);
    }
}
