package com.eygarxion.deadmeridian.effect;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.neoforged.neoforge.common.EffectCure;

import java.util.Set;

public class ExposedEffect extends MobEffect {
    public ExposedEffect() {
        super(MobEffectCategory.HARMFUL, 0xB23A2C);
    }

    @Override
    public void fillEffectCures(Set<EffectCure> cures, MobEffectInstance instance) {
    }
}
