package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.AccessoryClient;
import com.eygarxion.deadmeridian.client.FinisherStage;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.layers.CustomHeadLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(LivingEntityRenderer.class)
public abstract class LivingEntityRendererPoseMixin {
    @Shadow
    protected EntityModel<?> model;

    @Inject(method = "render(Lnet/minecraft/world/entity/LivingEntity;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/client/model/EntityModel;setupAnim(Lnet/minecraft/world/entity/Entity;FFFFF)V",
                    shift = At.Shift.AFTER))
    private void deadmeridian$pose(LivingEntity entity, float yaw, float partial, PoseStack stack, MultiBufferSource buffers, int light,
            CallbackInfo callback) {
        FinisherStage.pose(entity, model, partial);
    }

    @WrapOperation(method = "render(Lnet/minecraft/world/entity/LivingEntity;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V",
            at = @At(value = "INVOKE",
                    target = "Lnet/minecraft/client/renderer/entity/layers/RenderLayer;render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/world/entity/Entity;FFFFFF)V"))
    private void deadmeridian$carry(RenderLayer<?, ?> layer, PoseStack stack, MultiBufferSource buffers, int light, Entity entity, float swing,
            float amount, float partial, float age, float yaw, float pitch, Operation<Void> draw) {
        if (layer instanceof CustomHeadLayer<?, ?> && entity.getId() == AccessoryClient.hiddenHead) {
            return;
        }
        boolean carried = FinisherStage.carries(entity, layer);
        if (carried && AccessoryClient.hiddenBody) {
            return;
        }
        if (carried) {
            stack.pushPose();
            FinisherStage.carry(stack);
        }
        draw.call(layer, stack, buffers, light, entity, swing, amount, partial, age, yaw, pitch);
        if (carried) {
            stack.popPose();
        }
    }
}
