package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Runner;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class RunnerModel extends HierarchicalModel<Runner> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("runner"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart rightArm;
    private final ModelPart leftArm;
    private final ModelPart rightLeg;
    private final ModelPart leftLeg;

    public RunnerModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        head = body.getChild("head");
        rightArm = body.getChild("right_arm");
        leftArm = body.getChild("left_arm");
        rightLeg = root.getChild("right_leg");
        leftLeg = root.getChild("left_leg");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(0, 16).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F), PartPose.offset(-1.9F, -12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(0, 16).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F), PartPose.offset(1.9F, -12.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-4.0F, -12.0F, -2.0F, 8.0F, 12.0F, 4.0F)
                .texOffs(32, 16).addBox(-4.5F, -12.3F, -2.5F, 9.0F, 10.0F, 5.0F)
                .texOffs(20, 32).addBox(-3.5F, -13.0F, 2.5F, 7.0F, 4.0F, 2.0F), PartPose.offset(0.0F, -12.0F, 0.0F));

        body.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F)
                .texOffs(38, 32).addBox(-3.0F, -1.0F, -4.4F, 6.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -12.0F, 0.0F));

        body.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(16, 16).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F)
                .texOffs(0, 32).addBox(-3.5F, -2.5F, -2.5F, 5.0F, 8.0F, 5.0F), PartPose.offset(-5.0F, -10.0F, 0.0F));
        body.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(16, 16).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F)
                .texOffs(0, 32).mirror().addBox(-1.5F, -2.5F, -2.5F, 5.0F, 8.0F, 5.0F), PartPose.offset(5.0F, -10.0F, 0.0F));

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Runner entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;
        head.yRot = yaw;
        head.xRot = headPitch * Mth.DEG_TO_RAD;
        head.zRot = Mth.sin(ageInTicks * 1.3F) * Mth.sin(ageInTicks * 0.21F) * 0.1F;
        boolean sprinting = entity.isAggressive() && limbSwingAmount > 0.35F;

        if (sprinting) {
            float amount = Math.min(limbSwingAmount, 1.0F);
            float step = limbSwing * 0.7F;
            float swing = Mth.cos(step);
            float lean = 0.45F * amount;
            body.xRot = lean;
            body.y += 0.5F * amount - Math.abs(Mth.sin(step)) * 1.2F * amount;
            head.xRot -= lean;
            rightLeg.xRot = swing * 1.25F * amount;
            leftLeg.xRot = -swing * 1.25F * amount;
            rightLeg.z -= lean * 2.0F;
            leftLeg.z -= lean * 2.0F;
            rightArm.xRot = -swing * 1.4F * amount - 0.2F * amount;
            leftArm.xRot = swing * 1.4F * amount - 0.2F * amount;
            rightArm.zRot = 0.15F * amount;
            leftArm.zRot = -0.15F * amount;
        } else {
            Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 1.0F);
            gait.head(head, yaw);
            gait.torso(body);
            gait.legs(rightLeg, leftLeg);
            if (entity.isAggressive()) {
                rightArm.xRot = -1.45F + Mth.sin(ageInTicks * 0.3F) * 0.1F;
                leftArm.xRot = -1.45F - Mth.sin(ageInTicks * 0.3F) * 0.1F;
                gait.arms(rightArm, leftArm, 0.0F);
            } else {
                gait.arms(rightArm, leftArm, 0.3F);
            }
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot = -2.2F + strike * 1.6F;
            rightArm.yRot = -0.3F * strike;
            leftArm.xRot = Mth.lerp(strike, leftArm.xRot, -1.2F);
        }
    }
}
