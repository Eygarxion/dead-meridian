package com.eygarxion.deadmeridian.mixin.bag;

import com.eygarxion.deadmeridian.client.FinisherClient;
import com.eygarxion.deadmeridian.client.FinisherStage;
import com.jaxson.bag.client.KillCam;
import com.jaxson.bag.net.HitPayload;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = KillCam.class, remap = false)
public abstract class BagKillCamMixin {
    @Unique
    private static final double deadmeridian$SEEN = 1.0;
    @Unique
    private static boolean deadmeridian$leave;

    @Shadow
    private static boolean on;

    @Shadow
    static double time() {
        throw new AssertionError();
    }

    @Shadow
    public static void stop() {
        throw new AssertionError();
    }

    @Inject(method = "wanted", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$busy(HitPayload hit, CallbackInfoReturnable<Boolean> result) {
        if (FinisherClient.active() || FinisherStage.stages(hit.entity())) {
            result.setReturnValue(false);
        }
    }

    @Inject(method = "key", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$settle(int action, CallbackInfo callback) {
        if (on && action == 1 && time() < deadmeridian$SEEN) {
            deadmeridian$leave = true;
            callback.cancel();
        }
    }

    @Inject(method = "camera", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$leave(CallbackInfoReturnable<double[]> result) {
        if (!on) {
            deadmeridian$leave = false;
        } else if (FinisherClient.active() || deadmeridian$leave && time() >= deadmeridian$SEEN) {
            deadmeridian$leave = false;
            stop();
            result.setReturnValue(null);
        }
    }
}
