package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.registry.ModEffects;
import net.minecraft.client.Minecraft;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;


public final class StatusParticles {
    private StatusParticles() {
    }

    public static boolean shown(LivingEntity entity, ParticleOptions particle) {
        Minecraft minecraft = Minecraft.getInstance();
        if (entity != minecraft.player || minecraft.getCameraEntity() != entity || !minecraft.options.getCameraType().isFirstPerson()) {
            return true;
        }
        boolean own = false;
        for (MobEffectInstance effect : entity.getActiveEffects()) {
            if (!effect.isVisible() || !same(effect.getParticleOptions(), particle)) {
                continue;
            }
            if (!effect.is(ModEffects.BLEEDING) && !effect.is(ModEffects.INFECTION)) {
                return true;
            }
            own = true;
        }
        return !own;
    }

    private static boolean same(ParticleOptions first, ParticleOptions second) {
        return first instanceof ColorParticleOption a && second instanceof ColorParticleOption b && a.getType() == b.getType()
                && a.getRed() == b.getRed() && a.getGreen() == b.getGreen() && a.getBlue() == b.getBlue() && a.getAlpha() == b.getAlpha();
    }
}
