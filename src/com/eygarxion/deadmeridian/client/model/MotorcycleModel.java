package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class MotorcycleModel extends EntityModel<Motorcycle> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("motorcycle"), "main");

    private final ModelPart root;
    private final ModelPart front;
    private final ModelPart frontWheel;
    private final ModelPart rearWheel;

    public MotorcycleModel(ModelPart model) {
        root = model;
        front = model.getChild("front");
        frontWheel = front.getChild("fork").getChild("front_wheel");
        rearWheel = model.getChild("rear_wheel");
    }

    public static LayerDefinition create() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-3.0F, -12.0F, -5.0F, 6.0F, 7.0F, 9.0F)
                .texOffs(186, 18).addBox(-4.0F, -10.0F, -2.0F, 8.0F, 4.0F, 4.0F)
                .texOffs(160, 18).addBox(-2.0F, -16.0F, -4.0F, 4.0F, 4.0F, 5.0F)
                .texOffs(82, 18).addBox(-3.0F, -5.0F, -6.0F, 6.0F, 1.0F, 10.0F)
                .texOffs(62, 0).addBox(-3.0F, -20.0F, -7.0F, 6.0F, 5.0F, 10.0F)
                .texOffs(210, 18).addBox(-2.0F, -21.0F, -6.0F, 4.0F, 1.0F, 7.0F)
                .texOffs(172, 31).addBox(-1.0F, -22.0F, -5.0F, 2.0F, 1.0F, 2.0F)
                .texOffs(154, 0).addBox(-3.0F, -17.0F, 3.0F, 6.0F, 2.0F, 12.0F)
                .texOffs(54, 18).addBox(-3.0F, -15.0F, 3.0F, 6.0F, 4.0F, 8.0F)
                .texOffs(114, 18).addBox(-2.0F, -15.0F, 11.0F, 4.0F, 1.0F, 10.0F)
                .texOffs(114, 31).addBox(-2.0F, -14.0F, 20.0F, 4.0F, 4.0F, 1.0F)
                .texOffs(42, 31).addBox(-4.0F, -20.0F, 17.0F, 8.0F, 3.0F, 3.0F)
                .texOffs(190, 0).addBox(2.0F, -14.0F, 11.0F, 3.0F, 6.0F, 8.0F)
                .texOffs(142, 18).addBox(-5.0F, -14.0F, 12.0F, 3.0F, 5.0F, 6.0F)
                .texOffs(212, 0).addBox(2.0F, -8.0F, 3.0F, 1.0F, 2.0F, 11.0F)
                .texOffs(0, 18).addBox(-3.0F, -8.0F, 3.0F, 1.0F, 2.0F, 11.0F)
                .texOffs(102, 31).addBox(-5.0F, -13.0F, -5.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(94, 0).addBox(-5.0F, -9.0F, -5.0F, 2.0F, 2.0F, 13.0F)
                .texOffs(124, 0).addBox(-6.0F, -11.0F, 8.0F, 3.0F, 3.0F, 12.0F)
                .texOffs(0, 38).addBox(-5.0F, -6.0F, 4.0F, 10.0F, 1.0F, 1.0F)
                .texOffs(0, 31).addBox(-4.0F, -17.0F, 12.0F, 8.0F, 1.0F, 6.0F)
                .texOffs(110, 31).addBox(3.0F, -11.0F, 4.0F, 1.0F, 5.0F, 1.0F)
                .texOffs(180, 31).addBox(3.0F, -11.0F, 5.0F, 2.0F, 1.0F, 2.0F)
                .texOffs(232, 18).addBox(-1.0F, -22.0F, -9.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(92, 31).addBox(-1.0F, -15.0F, 11.0F, 2.0F, 3.0F, 3.0F), PartPose.ZERO);
        body.addOrReplaceChild("down_tube", CubeListBuilder.create()
                .texOffs(16, 0).addBox(-1.0F, 1.0F, -1.0F, 2.0F, 15.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -21.0F, -8.0F, -0.2443F, 0.0F, 0.0F));
        body.addOrReplaceChild("left_shock", CubeListBuilder.create()
                .texOffs(178, 18).addBox(0.0F, 0.0F, -0.5F, 1.0F, 8.0F, 1.0F), PartPose.offsetAndRotation(3.0F, -14.0F, 7.0F, 0.5934F, 0.0F, 0.0F));
        body.addOrReplaceChild("right_shock", CubeListBuilder.create()
                .texOffs(182, 18).addBox(0.0F, 0.0F, -0.5F, 1.0F, 8.0F, 1.0F), PartPose.offsetAndRotation(-4.0F, -14.0F, 7.0F, 0.5934F, 0.0F, 0.0F));
        PartDefinition rearWheel = root.addOrReplaceChild("rear_wheel", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F)
                .texOffs(64, 31).addBox(-2.0F, -1.5F, -1.5F, 4.0F, 3.0F, 3.0F), PartPose.offset(0.0F, -6.5F, 13.5F));
        rearWheel.addOrReplaceChild("rear_tire0", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, 0.7854F, 0.0F, 0.0F));
        rearWheel.addOrReplaceChild("rear_tire1", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, 1.5708F, 0.0F, 0.0F));
        rearWheel.addOrReplaceChild("rear_tire2", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, 2.3562F, 0.0F, 0.0F));
        PartDefinition front = root.addOrReplaceChild("front", CubeListBuilder.create()
                .texOffs(28, 31).addBox(-2.0F, -1.0F, -4.0F, 4.0F, 4.0F, 3.0F)
                .texOffs(188, 31).addBox(-1.0F, -2.0F, -2.0F, 2.0F, 1.0F, 2.0F), PartPose.offset(0.0F, -21.0F, -8.0F));
        PartDefinition risers = front.addOrReplaceChild("risers", CubeListBuilder.create()
                .texOffs(124, 31).addBox(-2.0F, -3.0F, 0.0F, 1.0F, 3.0F, 1.0F)
                .texOffs(128, 31).addBox(1.0F, -3.0F, 0.0F, 1.0F, 3.0F, 1.0F)
                .texOffs(124, 31).addBox(-2.0F, -6.0F, 0.0F, 1.0F, 3.0F, 1.0F)
                .texOffs(128, 31).addBox(1.0F, -6.0F, 0.0F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.0F, 0.0F, 0.0F, -0.985F, 0.0F, 0.0F));
        risers.addOrReplaceChild("bars", CubeListBuilder.create()
                .texOffs(208, 31).addBox(-7.0F, -1.0F, -0.5F, 14.0F, 1.0F, 1.0F)
                .texOffs(22, 38).addBox(-9.0F, -1.0F, -0.5F, 2.0F, 1.0F, 1.0F)
                .texOffs(28, 38).addBox(7.0F, -1.0F, -0.5F, 2.0F, 1.0F, 1.0F)
                .texOffs(34, 38).addBox(6.0F, -2.0F, -0.5F, 1.0F, 1.0F, 1.0F)
                .texOffs(196, 31).addBox(6.0F, -4.0F, -0.5F, 2.0F, 2.0F, 1.0F)
                .texOffs(38, 38).addBox(-7.0F, -2.0F, -0.5F, 1.0F, 1.0F, 1.0F)
                .texOffs(202, 31).addBox(-8.0F, -4.0F, -0.5F, 2.0F, 2.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -6.0F, 0.5F, 0.985F, 0.0F, 0.0F));
        PartDefinition fork = front.addOrReplaceChild("fork", CubeListBuilder.create()
                .texOffs(24, 0).addBox(3.0F, 0.0F, -0.5F, 1.0F, 16.0F, 1.0F)
                .texOffs(28, 0).addBox(-4.0F, 0.0F, -0.5F, 1.0F, 16.0F, 1.0F)
                .texOffs(132, 31).addBox(-4.0F, 0.0F, -1.0F, 8.0F, 1.0F, 2.0F)
                .texOffs(152, 31).addBox(-4.0F, 4.0F, -1.0F, 8.0F, 1.0F, 2.0F)
                .texOffs(24, 18).addBox(-2.0F, 8.0F, -5.0F, 4.0F, 1.0F, 11.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, -0.4189F, 0.0F, 0.0F));
        PartDefinition frontWheel = fork.addOrReplaceChild("front_wheel", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F)
                .texOffs(78, 31).addBox(-2.0F, -1.5F, -1.5F, 4.0F, 3.0F, 3.0F), PartPose.offset(0.0F, 15.9F, -0.0F));
        frontWheel.addOrReplaceChild("front_tire0", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, 0.7854F, 0.0F, 0.0F));
        frontWheel.addOrReplaceChild("front_tire1", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, 1.5708F, 0.0F, 0.0F));
        frontWheel.addOrReplaceChild("front_tire2", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -6.5F, -2.5F, 3.0F, 13.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -0.0F, -0.0F, 2.3562F, 0.0F, 0.0F));
        return LayerDefinition.create(mesh, 256, 128);
    }

    @Override
    public void setupAnim(Motorcycle bike, float limbSwing, float limbSwingAmount, float partial, float headYaw, float headPitch) {
        float spin = Mth.lerp(partial, bike.wheelO, bike.wheel);
        frontWheel.xRot = spin;
        rearWheel.xRot = spin;
        front.yRot = Mth.lerp(partial, bike.steerO, bike.steer) * Mth.DEG_TO_RAD;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        root.render(pose, buffer, light, overlay, color);
    }
}
