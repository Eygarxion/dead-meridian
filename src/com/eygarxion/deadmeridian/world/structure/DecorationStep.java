package com.eygarxion.deadmeridian.world.structure;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.GenerationStep;

public interface DecorationStep {
    int UNKNOWN = Integer.MAX_VALUE;

    int deadmeridian$step();

    static boolean beforeStructures(RandomSource random) {
        return random instanceof DecorationStep source && source.deadmeridian$step() < GenerationStep.Decoration.SURFACE_STRUCTURES.ordinal();
    }
}
