package com.helcar.deadmeridian.arsenal.mixin;

import com.helcar.deadmeridian.arsenal.client.ParkourAnimations;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;


@Mixin(LivingEntity.class)
public abstract class LivingEntitySwimMixin {
    @Inject(method = "getSwimAmount", at = @At("HEAD"), cancellable = true)
    private void deadmeridian$slide(float partialTick, CallbackInfoReturnable<Float> callback) {
        if ((Object) this instanceof Player player && ParkourAnimations.sliding(player)) {
            callback.setReturnValue(0.0F);
        }
    }
}
