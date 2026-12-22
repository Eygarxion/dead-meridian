package com.eygarxion.deadmeridian.world.city;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;


public interface CityCanvas {
    boolean writable(int x, int z);

    int surface(int x, int z);

    boolean wet(int x, int z);

    BlockState get(int x, int y, int z);

    void set(int x, int y, int z, BlockState state);

    void decor(int x, int y, int z, String id, Direction facing);
}
