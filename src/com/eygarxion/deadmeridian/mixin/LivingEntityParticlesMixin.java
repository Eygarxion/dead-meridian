package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.StatusParticles;
import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(LivingEntity.class)
public abstract class LivingEntityParticlesMixin {
    @WrapWithCondition(method = "tickEffects", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/Level;addParticle(Lnet/minecraft/core/particles/ParticleOptions;DDDDDD)V"))
    private boolean deadmeridian$clearView(Level level, ParticleOptions particle, double x, double y, double z, double dx, double dy, double dz) {
        return StatusParticles.shown((LivingEntity) (Object) this, particle);
    }
}
