package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.DecorBlock;
import com.eygarxion.deadmeridian.block.TurretBlockEntity;
import com.eygarxion.deadmeridian.entity.Seat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;

import java.util.List;

public class TurretRenderer implements BlockEntityRenderer<TurretBlockEntity> {
    public static final ModelResourceLocation HMG = ModelResourceLocation.standalone(DeadMeridian.id("block/hmg_turret_gun"));
    public static final ModelResourceLocation AA = ModelResourceLocation.standalone(DeadMeridian.id("block/aa_gun_gun"));

    public TurretRenderer(BlockEntityRendererProvider.Context context) {
    }

    @Override
    public void render(TurretBlockEntity turret, float partial, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        boolean aa = turret.kind() == TurretBlockEntity.Kind.AA;
        BakedModel model = Minecraft.getInstance().getModelManager().getModel(aa ? AA : HMG);
        Direction facing = turret.getBlockState().hasProperty(DecorBlock.FACING) ? turret.getBlockState().getValue(DecorBlock.FACING)
                : Direction.NORTH;
        float base = facing.toYRot();
        float yaw = 0.0F;
        float pitch = aa ? -18.0F : 0.0F;
        Entity rider = rider(turret);
        if (rider != null) {
            yaw = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partial, rider.yRotO, rider.getYRot()) - base), -100.0F, 100.0F);
            pitch = Mth.clamp(Mth.lerp(partial, rider.xRotO, rider.getXRot()), -60.0F, 35.0F);
        }
        float py = (aa ? 16.0F : 19.0F) / 16.0F;
        float pz = (aa ? 3.0F : 4.0F) / 16.0F;
        pose.pushPose();
        pose.translate(0.5, 0.0, 0.5);
        pose.mulPose(Axis.YP.rotationDegrees(180.0F - base));
        pose.translate(-0.5, 0.0, -0.5);
        pose.translate(0.5, py, 0.5 + pz - 0.5);
        pose.mulPose(Axis.YP.rotationDegrees(-yaw));
        pose.mulPose(Axis.XP.rotationDegrees(-pitch));
        Minecraft minecraft = Minecraft.getInstance();
        if (rider != null && rider == minecraft.getCameraEntity() && minecraft.options.getCameraType().isFirstPerson()) {
            pose.translate(0.0, aa ? -0.22 : -0.3, -0.22);
        }
        pose.translate(-0.5, -py, -(0.5 + pz - 0.5));
        Minecraft.getInstance().getBlockRenderer().getModelRenderer().renderModel(pose.last(), buffers.getBuffer(RenderType.cutout()),
                turret.getBlockState(), model, 1.0F, 1.0F, 1.0F, light, OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    private static Entity rider(TurretBlockEntity turret) {
        if (turret.getLevel() == null) {
            return null;
        }
        List<Seat> seats = turret.getLevel().getEntitiesOfClass(Seat.class, new AABB(turret.getBlockPos()));
        for (Seat seat : seats) {
            if (!seat.getPassengers().isEmpty()) {
                return seat.getPassengers().get(0);
            }
        }
        return null;
    }

    @Override
    public AABB getRenderBoundingBox(TurretBlockEntity turret) {
        return new AABB(turret.getBlockPos()).inflate(1.5);
    }
}
