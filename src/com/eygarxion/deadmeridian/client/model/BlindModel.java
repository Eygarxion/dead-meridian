package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.BlindZombie;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class BlindModel extends HierarchicalModel<BlindZombie> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("blind"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart leftArm;
    private final ModelPart rightLeg;
    private final ModelPart leftLeg;

    public BlindModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        head = body.getChild("head");
        jaw = head.getChild("jaw");
        rightArm = body.getChild("right_arm");
        leftArm = body.getChild("left_arm");
        rightLeg = root.getChild("right_leg");
        leftLeg = root.getChild("left_leg");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(0, 20).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 12.0F, 3.0F), PartPose.offset(-2.0F, -12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(0, 20).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 12.0F, 3.0F), PartPose.offset(2.0F, -12.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(28, 0).addBox(-4.0F, -12.0F, -2.0F, 8.0F, 12.0F, 4.0F)
                .texOffs(0, 0).addBox(-4.5F, -12.4F, -2.5F, 9.0F, 15.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -12.0F, 0.0F, 0.18F, 0.0F, 0.0F));

        PartDefinition head = body.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(12, 20).addBox(-4.0F, -7.0F, -4.0F, 8.0F, 5.0F, 8.0F)
                .texOffs(0, 44).addBox(-4.5F, -7.5F, -5.0F, 6.0F, 5.0F, 3.0F)
                .texOffs(28, 35).addBox(0.0F, -10.0F, -3.0F, 5.0F, 4.0F, 5.0F)
                .texOffs(34, 44).addBox(-4.0F, -10.0F, -1.0F, 4.0F, 3.0F, 4.0F)
                .texOffs(50, 44).addBox(3.5F, -6.0F, -2.0F, 2.0F, 3.0F, 3.0F)
                .texOffs(0, 52).addBox(-5.0F, -5.0F, 0.0F, 2.0F, 3.0F, 3.0F)
                .texOffs(22, 52).addBox(1.5F, -4.0F, -4.8F, 2.0F, 2.0F, 1.0F)
                .texOffs(10, 52).addBox(-2.0F, -12.0F, 0.0F, 3.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(0.0F, -12.0F, -0.5F, -0.1F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(0, 35).addBox(-3.5F, 0.0F, -7.5F, 7.0F, 2.0F, 7.0F), PartPose.offsetAndRotation(0.0F, -2.0F, 3.5F, 0.05F, 0.0F, 0.0F));

        body.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(52, 0).addBox(-2.0F, -2.0F, -1.5F, 3.0F, 13.0F, 3.0F)
                .texOffs(18, 44).addBox(-2.5F, -2.5F, -2.0F, 4.0F, 4.0F, 4.0F), PartPose.offset(-5.0F, -10.0F, 0.0F));
        body.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(52, 0).mirror().addBox(-1.0F, -2.0F, -1.5F, 3.0F, 13.0F, 3.0F)
                .texOffs(18, 44).mirror().addBox(-1.5F, -2.5F, -2.0F, 4.0F, 4.0F, 4.0F), PartPose.offset(5.0F, -10.0F, 0.0F));

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(BlindZombie entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.85F);
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;

        head.yRot = yaw * 0.5F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.3F;
        head.zRot = Mth.sin(ageInTicks * 0.06F + Anim.seed(entity)) * 0.12F;
        gait.head(head, yaw);
        gait.torso(body);
        gait.legs(rightLeg, leftLeg);
        jaw.xRot += (Mth.sin(ageInTicks * 0.09F) * 0.5F + 0.5F) * 0.12F;

        if (entity.isAggressive()) {
            float grope = ageInTicks * 0.25F;
            rightArm.xRot = -1.3F + Mth.sin(grope) * 0.22F;
            leftArm.xRot = -1.3F + Mth.sin(grope + 1.7F) * 0.22F;
            rightArm.yRot = Mth.sin(grope * 0.7F) * 0.2F;
            leftArm.yRot = -Mth.sin(grope * 0.7F) * 0.2F;
            gait.arms(rightArm, leftArm, 0.0F);
        } else {
            gait.arms(rightArm, leftArm, 0.35F);
        }

        float listen = Anim.rise(entity.listenAnimation, ageInTicks, 0.15F);
        if (listen > 0.0F) {
            float twitch = Mth.sin(ageInTicks * 2.2F) * 0.08F;
            Anim.blendRotation(head, -0.25F, head.yRot + twitch, 0.5F + twitch, listen);
            jaw.xRot = Mth.lerp(listen, jaw.xRot, 0.32F);
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot -= strike * 1.1F;
            leftArm.xRot -= strike * 1.1F;
            jaw.xRot += strike * 0.25F;
        }
    }
}
