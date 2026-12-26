package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.FinisherClient;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "com.github.exopandora.shouldersurfing.client.renderer.CameraEntityRenderer", remap = false)
public abstract class ShoulderSurfingMixin {
    @Inject(method = "preRenderCameraEntity", at = @At("HEAD"), cancellable = true, require = 0, remap = false)
    private void deadmeridian$solid(Entity entity, float partial, CallbackInfoReturnable<Boolean> callback) {
        if (FinisherClient.active()) {
            callback.setReturnValue(false);
        }
    }
}
