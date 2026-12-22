package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.AccessoryClient;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;


@Mixin(GameRenderer.class)
public abstract class GameRendererMixin {
    @Inject(method = "getNightVisionScale", at = @At("HEAD"), cancellable = true)
    private static void deadmeridian$goggleScale(LivingEntity entity, float partialTick, CallbackInfoReturnable<Float> cir) {
        if (entity instanceof LocalPlayer player && AccessoryClient.gogglesDown(player)) {
            cir.setReturnValue(1.0F);
        }
    }
}
