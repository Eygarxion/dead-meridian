package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import net.minecraft.core.RegistryAccess;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;

import java.util.Optional;

public interface Distributed {
    Optional<Profile> profile();

    boolean forced();

    boolean siteFits(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed, LevelHeightAccessor heights, int x, int z);
}
