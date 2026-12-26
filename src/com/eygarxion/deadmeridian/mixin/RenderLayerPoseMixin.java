package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.client.FinisherStage;
import com.eygarxion.deadmeridian.client.rig.Puppet;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(RenderLayer.class)
public abstract class RenderLayerPoseMixin {
    @Inject(method = "coloredCutoutModelCopyLayerRender", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/model/EntityModel;setupAnim(Lnet/minecraft/world/entity/Entity;FFFFF)V", shift = At.Shift.AFTER))
    private static void deadmeridian$pose(EntityModel<?> parent, EntityModel<?> model, ResourceLocation texture, PoseStack stack, MultiBufferSource buffers, int light, LivingEntity entity,
                                          float swing, float amount, float age, float yaw, float pitch, float partial, int color, CallbackInfo callback) {
        FinisherStage.pose(entity, model, partial);
    }

    @Inject(method = "coloredCutoutModelCopyLayerRender", at = @At("RETURN"))
    private static void deadmeridian$rest(EntityModel<?> parent, EntityModel<?> model, ResourceLocation texture, PoseStack stack, MultiBufferSource buffers, int light, LivingEntity entity,
                                          float swing, float amount, float age, float yaw, float pitch, float partial, int color, CallbackInfo callback) {
        Puppet.rest(model);
    }
}
