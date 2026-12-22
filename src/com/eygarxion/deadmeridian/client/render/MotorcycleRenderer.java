package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.MotorcycleModel;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;


public class MotorcycleRenderer extends EntityRenderer<Motorcycle> {
    private static final ResourceLocation TEXTURE = DeadMeridian.id("textures/entity/motorcycle.png");
    private final MotorcycleModel model;

    public MotorcycleRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.model = new MotorcycleModel(context.bakeLayer(MotorcycleModel.LAYER));
        this.shadowRadius = 0.6F;
    }

    @Override
    public void render(Motorcycle bike, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180.0F - Mth.rotLerp(partialTick, bike.yRotO, bike.getYRot())));
        pose.translate(0.0, 0.0, Motorcycle.REAR_AXLE);
        pose.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partialTick, bike.riseO, bike.rise)));
        pose.translate(0.0, 0.0, -Motorcycle.REAR_AXLE);
        pose.mulPose(Axis.XP.rotationDegrees(Mth.lerp(partialTick, bike.pitchO, bike.pitch)));
        pose.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partialTick, bike.leanO, bike.lean)));
        pose.scale(-1.0F, -1.0F, 1.0F);
        model.setupAnim(bike, 0.0F, 0.0F, partialTick, 0.0F, 0.0F);
        model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(TEXTURE)), light, OverlayTexture.NO_OVERLAY, -1);
        pose.popPose();
        super.render(bike, entityYaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Motorcycle bike) {
        return TEXTURE;
    }
}
