package com.helcar.kiyamet.mixin;

import net.minecraft.world.entity.monster.Zombie;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;


@Mixin(Zombie.class)
public abstract class ZombieMixin {
    @Inject(method = "isSunSensitive", at = @At("HEAD"), cancellable = true)
    private void kiyamet$ignoreSunlight(CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(false);
    }

    @Inject(method = "convertsInWater", at = @At("HEAD"), cancellable = true)
    private void kiyamet$stayZombie(CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(false);
    }
}
