package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.rig.Pose;
import com.eygarxion.deadmeridian.client.rig.RigMesh;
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
    private final RigMesh mesh;
    private final int front;
    private final int frontWheel;
    private final int rearWheel;

    public MotorcycleRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.mesh = RigMesh.load(context.getResourceManager(), "motorcycle", "entity/motorcycle");
        this.front = mesh.bones.find("front");
        this.frontWheel = mesh.bones.find("front_wheel");
        this.rearWheel = mesh.bones.find("rear_wheel");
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
        float spin = Mth.wrapDegrees(Mth.lerp(partialTick, bike.wheelO, bike.wheel) * Mth.RAD_TO_DEG);
        Pose turns = mesh.loosen();
        turns.turn(frontWheel, spin, 0.0F, 0.0F);
        turns.turn(rearWheel, spin, 0.0F, 0.0F);
        turns.turn(front, 0.0F, Mth.lerp(partialTick, bike.steerO, bike.steer), 0.0F);
        mesh.set();
        mesh.draw(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(TEXTURE)), light, OverlayTexture.NO_OVERLAY, -1);
        pose.popPose();
        super.render(bike, entityYaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Motorcycle bike) {
        return TEXTURE;
    }
}
