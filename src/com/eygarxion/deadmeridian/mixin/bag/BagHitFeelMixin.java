package com.eygarxion.deadmeridian.mixin.bag;

import com.eygarxion.deadmeridian.client.FinisherClient;
import com.jaxson.bag.client.HitFeel;
import com.jaxson.bag.net.HitPayload;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = HitFeel.class, remap = false)
public abstract class BagHitFeelMixin {
    @Inject(method = "onHit", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$steady(HitPayload hit, Vec3 at, CallbackInfo callback) {
        if (FinisherClient.active()) {
            callback.cancel();
        }
    }
}
