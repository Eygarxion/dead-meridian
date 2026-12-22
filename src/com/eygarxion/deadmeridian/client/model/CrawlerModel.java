package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Crawler;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class CrawlerModel extends HierarchicalModel<Crawler> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("crawler"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart rightArm;
    private final ModelPart leftArm;
    private final ModelPart guts;

    public CrawlerModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        head = body.getChild("head");
        rightArm = body.getChild("right_arm");
        leftArm = body.getChild("left_arm");
        guts = body.getChild("guts");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-4.0F, -10.0F, -2.0F, 8.0F, 10.0F, 4.0F)
                .texOffs(24, 16).addBox(-3.5F, 0.0F, -1.5F, 7.0F, 1.0F, 3.0F), PartPose.offsetAndRotation(0.0F, -2.2F, 4.0F, 1.48F, 0.0F, 0.0F));

        body.addOrReplaceChild("guts", CubeListBuilder.create()
                .texOffs(20, 16).addBox(-0.5F, 0.0F, -0.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(12, 16).addBox(-2.5F, 0.0F, -1.5F, 2.0F, 3.0F, 2.0F)
                .texOffs(44, 16).addBox(0.5F, 0.5F, -1.0F, 2.0F, 2.0F, 2.0F), PartPose.offsetAndRotation(0.0F, 1.0F, 0.0F, 0.1F, 0.0F, 0.0F));

        body.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F), PartPose.offsetAndRotation(0.0F, -10.0F, 0.0F, -1.3F, 0.0F, 0.0F));

        body.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(0, 16).addBox(-1.5F, -1.0F, -1.5F, 3.0F, 11.0F, 3.0F), PartPose.offsetAndRotation(-5.0F, -8.5F, 0.0F, -2.4F, 0.0F, 0.0F));
        body.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(0, 16).mirror().addBox(-1.5F, -1.0F, -1.5F, 3.0F, 11.0F, 3.0F), PartPose.offsetAndRotation(5.0F, -8.5F, 0.0F, -2.4F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Crawler entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        float amount = Math.min(limbSwingAmount * 1.6F, 1.0F);
        float cycle = Anim.seed(entity) + limbSwing * 0.42F;
        float reachRight = Mth.sin(cycle);
        float reachLeft = -reachRight;
        float breath = Mth.sin(ageInTicks * 0.06F + Anim.seed(entity));

        head.zRot = -netHeadYaw * Mth.DEG_TO_RAD * 0.5F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.4F + breath * 0.03F - reachRight * 0.04F * amount;

        rightArm.xRot += -0.45F * reachRight * amount;
        leftArm.xRot += -0.45F * reachLeft * amount;
        rightArm.yRot = Math.max(0.0F, Mth.cos(cycle)) * 0.22F * amount;
        leftArm.yRot = -Math.max(0.0F, -Mth.cos(cycle)) * 0.22F * amount;
        rightArm.zRot = -0.12F;
        leftArm.zRot = 0.12F;

        float pull = Math.abs(Mth.cos(cycle));
        body.zRot = reachRight * 0.035F * amount;
        body.yRot = reachRight * 0.05F * amount;
        body.z -= pull * 0.8F * amount;
        body.xRot += breath * 0.01F;
        guts.xRot += Mth.sin(cycle * 2.0F + 0.8F) * 0.12F * amount + breath * 0.04F;
        guts.zRot = reachRight * 0.08F * amount;

        if (amount < 0.05F) {
            float twitch = Mth.clamp(Mth.sin(ageInTicks * 0.31F + Anim.seed(entity)) * 4.0F - 3.0F, 0.0F, 1.0F);
            rightArm.xRot -= twitch * 0.12F;
            head.zRot += twitch * 0.08F;
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot -= strike * 0.5F;
            leftArm.xRot -= strike * 0.35F;
            head.xRot -= strike * 0.25F;
        }
    }
}
