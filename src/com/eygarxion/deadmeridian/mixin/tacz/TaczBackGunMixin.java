package com.eygarxion.deadmeridian.mixin.tacz;

import com.eygarxion.deadmeridian.compat.SwingView;
import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.renderer.other.HumanoidOffhandRender;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = HumanoidOffhandRender.class, remap = false)
public abstract class TaczBackGunMixin {
    @Inject(method = "renderGun", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$behind(LivingEntity entity, PoseStack stack, MultiBufferSource buffers, int light, CallbackInfo callback) {
        if (SwingView.drawing(entity)) {
            callback.cancel();
        }
    }
}
