package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Swollen;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class SwollenModel extends HierarchicalModel<Swollen> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("swollen"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart belly;
    private final ModelPart chest;
    private final ModelPart head;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart leftLeg;

    public SwollenModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        belly = body.getChild("belly");
        chest = body.getChild("chest");
        head = chest.getChild("head");
        rightArm = chest.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = chest.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = root.getChild("right_leg");
        leftLeg = root.getChild("left_leg");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(66, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F), PartPose.offset(-3.0F, -10.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(66, 0).mirror().addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F), PartPose.offset(3.0F, -10.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(62, 15).addBox(-5.5F, -4.0F, -3.5F, 11.0F, 4.0F, 7.0F)
                .texOffs(0, 0).addBox(-5.0F, -12.0F, -3.5F, 10.0F, 8.0F, 7.0F), PartPose.offset(0.0F, -10.0F, 0.0F));

        body.addOrReplaceChild("belly", CubeListBuilder.create()
                .texOffs(68, 36).addBox(-5.5F, -7.0F, -2.0F, 11.0F, 2.0F, 3.0F)
                .texOffs(0, 36).addBox(-6.5F, -5.0F, -4.0F, 13.0F, 2.0F, 5.0F)
                .texOffs(0, 15).addBox(-7.0F, -3.0F, -5.5F, 14.0F, 5.0F, 7.0F)
                .texOffs(32, 27).addBox(-6.5F, 2.0F, -5.0F, 13.0F, 2.0F, 6.0F)
                .texOffs(36, 36).addBox(-5.5F, 4.0F, -3.5F, 11.0F, 2.0F, 5.0F)
                .texOffs(70, 27).addBox(-7.5F, -2.0F, -1.0F, 15.0F, 4.0F, 4.0F)
                .texOffs(0, 43).addBox(-4.0F, -2.0F, -6.5F, 2.0F, 2.0F, 1.0F)
                .texOffs(114, 36).addBox(2.0F, -1.5F, -6.5F, 3.0F, 3.0F, 1.0F)
                .texOffs(6, 43).addBox(-1.0F, 2.0F, -6.0F, 2.0F, 2.0F, 1.0F)
                .texOffs(12, 43).addBox(4.5F, -3.0F, -5.0F, 2.0F, 2.0F, 1.0F)
                .texOffs(122, 36).addBox(-8.0F, -1.0F, -2.0F, 1.0F, 2.0F, 2.0F), PartPose.offset(0.0F, -5.0F, -3.5F));

        PartDefinition chest = body.addOrReplaceChild("chest", CubeListBuilder.create()
                .texOffs(86, 0).addBox(-6.0F, -4.0F, -4.0F, 12.0F, 5.0F, 8.0F)
                .texOffs(0, 27).addBox(-4.5F, -5.5F, -3.5F, 9.0F, 2.0F, 7.0F)
                .texOffs(18, 43).addBox(3.0F, -3.5F, -5.0F, 2.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -12.0F, 0.0F));

        chest.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(34, 0).addBox(-4.0F, -7.0F, -4.0F, 8.0F, 7.0F, 8.0F)
                .texOffs(96, 36).addBox(-3.5F, -1.0F, -4.6F, 7.0F, 2.0F, 2.0F), PartPose.offset(0.0F, -5.0F, -0.5F));

        PartDefinition rightArm = chest.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(42, 15).addBox(-4.0F, -1.5F, -2.5F, 5.0F, 7.0F, 5.0F), PartPose.offsetAndRotation(-6.5F, -2.5F, 0.0F, 0.0F, 0.0F, 0.18F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(98, 15).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 7.0F, 4.0F), PartPose.offsetAndRotation(-1.5F, 5.5F, 0.0F, -0.2F, 0.0F, 0.0F));

        PartDefinition leftArm = chest.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(42, 15).mirror().addBox(-1.0F, -1.5F, -2.5F, 5.0F, 7.0F, 5.0F), PartPose.offsetAndRotation(6.5F, -2.5F, 0.0F, 0.0F, 0.0F, -0.18F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(98, 15).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 7.0F, 4.0F), PartPose.offsetAndRotation(1.5F, 5.5F, 0.0F, -0.2F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Swollen entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.75F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;

        head.yRot = yaw;
        head.xRot = headPitch * Mth.DEG_TO_RAD + 0.12F;
        head.zRot = Mth.sin(ageInTicks * 0.05F + Anim.seed(entity)) * 0.06F;
        gait.head(head, yaw);
        gait.legs(rightLeg, leftLeg);
        rightLeg.zRot += 0.06F;
        leftLeg.zRot -= 0.06F;
        body.zRot = swing * 0.12F * amount;
        body.x += gait.sway() * 0.6F;
        body.y += gait.bob() * 0.8F;
        chest.xRot += Mth.sin(ageInTicks * 0.11F) * 0.035F;

        float jiggle = Mth.sin(ageInTicks * 0.16F) * 0.02F + Math.abs(Mth.cos(gait.step())) * 0.05F * amount;
        belly.xScale = 1.0F + jiggle * 0.5F;
        belly.yScale = 1.0F + jiggle * 0.8F;
        belly.zScale = 1.0F + jiggle * 1.4F;
        belly.zRot = -swing * 0.07F * amount;

        if (entity.isAggressive()) {
            float reach = Mth.sin(ageInTicks * 0.2F) * 0.08F;
            rightArm.xRot = -1.2F + reach;
            leftArm.xRot = -1.2F - reach;
            rightArm.zRot = 0.1F;
            leftArm.zRot = -0.1F;
            rightForearm.xRot = -0.35F;
            leftForearm.xRot = -0.35F;
            gait.arms(rightArm, leftArm, 0.0F);
        } else {
            gait.arms(rightArm, leftArm, 0.15F);
            rightArm.zRot += Mth.sin(ageInTicks * 0.09F) * 0.03F + swing * 0.08F * amount;
            leftArm.zRot -= Mth.sin(ageInTicks * 0.09F) * 0.03F - swing * 0.08F * amount;
            rightForearm.xRot -= Math.max(0.0F, swing) * 0.25F * amount;
            leftForearm.xRot -= Math.max(0.0F, -swing) * 0.25F * amount;
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot -= strike * 0.9F;
            leftArm.xRot -= strike * 0.9F;
            chest.xRot += strike * 0.25F;
        }
    }
}
