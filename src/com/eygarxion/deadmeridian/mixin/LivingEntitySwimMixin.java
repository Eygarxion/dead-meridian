package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.FinisherStage;
import com.eygarxion.deadmeridian.client.ParkourAnimations;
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
        LivingEntity self = (LivingEntity) (Object) this;
        if (self instanceof Player player && ParkourAnimations.sliding(player) || FinisherStage.casts(self)) {
            callback.setReturnValue(0.0F);
        }
    }
}
