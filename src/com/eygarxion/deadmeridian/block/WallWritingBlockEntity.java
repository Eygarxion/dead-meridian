package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;


public class WallWritingBlockEntity extends BlockEntity {
    public WallWritingBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.WALL_WRITING.get(), pos, state);
    }
}
