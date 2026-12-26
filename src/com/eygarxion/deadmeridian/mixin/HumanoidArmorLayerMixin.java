package com.eygarxion.deadmeridian.mixin;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.AccessoryClient;
import com.eygarxion.deadmeridian.client.FirstPersonArmor;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;


@Mixin(HumanoidArmorLayer.class)
public abstract class HumanoidArmorLayerMixin {
    @Inject(method = "renderArmorPiece(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;Lnet/minecraft/world/entity/LivingEntity;Lnet/minecraft/world/entity/EquipmentSlot;ILnet/minecraft/client/model/HumanoidModel;FFFFFF)V",
            at = @At("HEAD"), cancellable = true)
    private void deadmeridian$hiddenHead(PoseStack pose, MultiBufferSource buffers, LivingEntity entity, EquipmentSlot slot, int light, HumanoidModel<?> model,
                                    float limbSwing, float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch, CallbackInfo ci) {
        if (slot == EquipmentSlot.HEAD && entity.getId() == AccessoryClient.hiddenHead) {
            ci.cancel();
        }
    }

    @Inject(method = "setPartVisibility", at = @At("TAIL"))
    private void deadmeridian$hiddenBody(HumanoidModel<?> model, EquipmentSlot slot, CallbackInfo ci) {
        if (AccessoryClient.hiddenBody && slot != EquipmentSlot.HEAD) {
            model.body.visible = false;
        }
    }

    @Inject(method = "renderModel(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/client/model/Model;ILnet/minecraft/resources/ResourceLocation;)V",
            at = @At("HEAD"), cancellable = true)
    private void deadmeridian$solidOutfit(PoseStack pose, MultiBufferSource buffers, int light, Model model, int color, ResourceLocation texture, CallbackInfo ci) {
        if (texture.getNamespace().equals(DeadMeridian.MOD_ID)) {
            FirstPersonArmor.lift(pose);
            model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(texture)), light, OverlayTexture.NO_OVERLAY, color);
            pose.popPose();
            ci.cancel();
        }
    }
}
