package com.eygarxion.deadmeridian.effect;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.LivingEntity;


public class StenchEffect extends MobEffect {
    public StenchEffect() {
        super(MobEffectCategory.HARMFUL, 0x6E7F2E);
    }

    @Override
    public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
        return duration % 8 == 0;
    }

    @Override
    public boolean applyEffectTick(LivingEntity entity, int amplifier) {
        if (entity.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.SNEEZE, entity.getX(), entity.getY() + entity.getBbHeight() * 0.6, entity.getZ(),
                    2, 0.35, 0.4, 0.35, 0.01);
        }
        return true;
    }
}
