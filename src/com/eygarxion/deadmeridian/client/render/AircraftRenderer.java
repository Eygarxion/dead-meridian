package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.rig.Pose;
import com.eygarxion.deadmeridian.client.rig.RigMesh;
import com.eygarxion.deadmeridian.entity.Aircraft;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;


public class AircraftRenderer extends EntityRenderer<Aircraft> {
    /** Glass seen by the pilot: some dirt, but nothing in the way. */
    private static final int FAINT = 0x46FFFFFF;

    private final RigMesh mesh;
    private final ResourceLocation texture;
    private final int glass;
    private final int rotor;
    private final int tail;

    public AircraftRenderer(EntityRendererProvider.Context context, String name) {
        super(context);
        this.mesh = RigMesh.load(context.getResourceManager(), name, "entity/" + name);
        this.texture = DeadMeridian.id("textures/entity/" + name + ".png");
        this.glass = mesh.bones.find("glass");
        this.rotor = mesh.bones.find("rotor");
        this.tail = mesh.bones.find("tail_rotor");
        this.shadowRadius = 1.2F;
    }

    @Override
    public void render(Aircraft aircraft, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        pose.mulPose(Axis.YP.rotationDegrees(180.0F - Mth.rotLerp(partialTick, aircraft.yRotO, aircraft.getYRot())));
        pose.mulPose(Axis.XP.rotationDegrees(-Mth.lerp(partialTick, aircraft.tiltO, aircraft.tilt)));
        pose.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(partialTick, aircraft.rollO, aircraft.roll)));
        pose.scale(-aircraft.kind.scale, -aircraft.kind.scale, aircraft.kind.scale);
        float spin = Mth.lerp(partialTick, aircraft.rotorO, aircraft.rotor) * Mth.RAD_TO_DEG;
        Pose turns = mesh.loosen();
        turns.turn(rotor, 0.0F, Mth.wrapDegrees(spin), 0.0F);
        float fast = Mth.wrapDegrees(spin * 2.2F);
        // the gyrocopter is pushed from behind, the tail rotor of the other one sits on its side
        boolean pusher = aircraft.kind == Aircraft.Kind.GYROCOPTER;
        turns.turn(tail, pusher ? 0.0F : fast, 0.0F, pusher ? fast : 0.0F);
        mesh.set();
        mesh.draw(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(texture)), light, OverlayTexture.NO_OVERLAY, glass);
        Minecraft minecraft = Minecraft.getInstance();
        boolean inside = minecraft.options.getCameraType().isFirstPerson() && aircraft.hasPassenger(minecraft.getCameraEntity());
        // this type leaves the depth alone, otherwise whoever sits behind the glass would be gone
        mesh.part(pose, glass, buffers.getBuffer(RenderType.entityNoOutline(texture)), light, OverlayTexture.NO_OVERLAY, inside ? FAINT : 0xFFFFFFFF);
        pose.popPose();
        super.render(aircraft, entityYaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Aircraft aircraft) {
        return texture;
    }
}
