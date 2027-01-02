package com.eygarxion.deadmeridian.mixin.bag;

import com.eygarxion.deadmeridian.client.FinisherStage;
import com.jaxson.bag.client.mc.CameraRenderState;
import com.jaxson.bag.client.mc.SubmitNodeCollector;
import com.jaxson.bag.client.ragdoll.DollViews;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = DollViews.class, remap = false)
public abstract class BagViewsMixin {
    @Inject(method = "still", cancellable = true, at = @At("HEAD"))
    private static void deadmeridian$hide(DollViews.View view, PoseStack pose, SubmitNodeCollector collector, CameraRenderState camera, Vec3 eye,
            ClientLevel level, CallbackInfoReturnable<Boolean> result) {
        BagViewAccessor body = (BagViewAccessor) (Object) view;
        if (FinisherStage.stages(body.deadmeridian$id()) || FinisherStage.stages(body.deadmeridian$source())) {
            result.setReturnValue(true);
        }
    }
}
