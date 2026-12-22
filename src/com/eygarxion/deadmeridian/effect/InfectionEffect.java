package com.eygarxion.deadmeridian.effect;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.neoforged.neoforge.common.EffectCure;
import java.util.Set;


public class InfectionEffect extends MobEffect {
    public static final int DURATION = 12000;
    public static final int HUNGER_STAGE = 9600;
    public static final int VEIN_STAGE = 6000;
    public static final int BLEED_STAGE = 3600;
    public static final int FINAL_STAGE = 1200;

    public InfectionEffect() {
        super(MobEffectCategory.HARMFUL, 0x4F6B1F);
    }

    @Override
    public void fillEffectCures(Set<EffectCure> cures, MobEffectInstance instance) {
    }
}
