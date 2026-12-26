package com.eygarxion.deadmeridian.block;

import net.minecraft.world.level.block.state.BlockState;

/** Marks the blocks that do something when a player uses them. Most of the decoration only stands around. */
public interface Usable {
    /** Some work only on one of their parts, or only as long as they are in a certain state. */
    default boolean usable(BlockState state) {
        return true;
    }
}
