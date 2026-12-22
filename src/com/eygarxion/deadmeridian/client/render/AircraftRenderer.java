package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.AircraftModel;
import com.eygarxion.deadmeridian.entity.Aircraft;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;


public class AircraftRenderer extends EntityRenderer<Aircraft> {
    private final AircraftModel model;
    private final ResourceLocation texture;

    public AircraftRenderer(EntityRendererProvider.Context context, ModelLayerLocation layer, String name) {
        super(context);
        this.model = new AircraftModel(context.bakeLayer(layer));
        this.texture = DeadMeridian.id("textures/entity/" + name + ".png");
        this.shadowRadius = 1.2F;
    }

    @Override
    public void render(Aircraft aircraft, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180.0F - Mth.rotLerp(partialTick, aircraft.yRotO, aircraft.getYRot())));
        pose.mulPose(Axis.XP.rotationDegrees(-Mth.lerp(partialTick, aircraft.tiltO, aircraft.tilt)));
        pose.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partialTick, aircraft.rollO, aircraft.roll)));
        pose.scale(-aircraft.kind.scale, -aircraft.kind.scale, aircraft.kind.scale);
        model.setupAnim(aircraft, 0.0F, 0.0F, aircraft.tickCount + partialTick, 0.0F, 0.0F);
        model.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(texture)), light, OverlayTexture.NO_OVERLAY, -1);
        model.renderGlass(pose, buffers.getBuffer(RenderType.entityTranslucent(texture)), light, OverlayTexture.NO_OVERLAY);
        pose.popPose();
        super.render(aircraft, entityYaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Aircraft aircraft) {
        return texture;
    }
}
