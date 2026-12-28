package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.world.structure.DecorationStep;
import net.minecraft.world.level.levelgen.WorldgenRandom;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(WorldgenRandom.class)
public abstract class WorldgenRandomMixin implements DecorationStep {
    @Unique
    private int deadmeridian$step = DecorationStep.UNKNOWN;

    @Inject(method = "setFeatureSeed", at = @At("HEAD"))
    private void deadmeridian$rememberStep(long levelSeed, int index, int decorationStep, CallbackInfo info) {
        deadmeridian$step = decorationStep;
    }

    @Override
    public int deadmeridian$step() {
        return deadmeridian$step;
    }
}
