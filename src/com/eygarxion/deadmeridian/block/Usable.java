package com.eygarxion.deadmeridian.block;

import net.minecraft.world.level.block.state.BlockState;

public interface Usable {
    default boolean usable(BlockState state) {
        return true;
    }
}
