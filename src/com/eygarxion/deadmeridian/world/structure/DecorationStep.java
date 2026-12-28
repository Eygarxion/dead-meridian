package com.eygarxion.deadmeridian.world.structure;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.GenerationStep;

public interface DecorationStep {
    int STRUCTURES = GenerationStep.Decoration.SURFACE_STRUCTURES.ordinal();
    int UNKNOWN = Integer.MAX_VALUE;

    int deadmeridian$step();

    static int of(RandomSource random) {
        return random instanceof DecorationStep source ? source.deadmeridian$step() : UNKNOWN;
    }
}
