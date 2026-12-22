package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Meltdown;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class MeltdownModel extends HierarchicalModel<Meltdown> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("meltdown"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart torso;
    private final ModelPart tank;
    private final ModelPart head;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart sludge;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;

    public MeltdownModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        torso = hips.getChild("torso");
        tank = torso.getChild("tank");
        head = torso.getChild("head");
        rightArm = torso.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = torso.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        sludge = leftForearm.getChild("sludge");
        rightLeg = root.getChild("right_leg");
        rightShin = rightLeg.getChild("right_shin");
        leftLeg = root.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(44, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 12.0F, 5.0F)
                .texOffs(144, 23).addBox(-3.0F, 10.0F, -3.0F, 6.0F, 3.0F, 6.0F), PartPose.offset(-3.5F, -24.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(148, 0).addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F)
                .texOffs(86, 23).addBox(-3.0F, 9.0F, -4.5F, 6.0F, 3.0F, 7.0F), PartPose.offset(0.0F, 12.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(44, 0).mirror().addBox(-2.5F, 0.0F, -2.5F, 5.0F, 12.0F, 5.0F)
                .texOffs(144, 23).mirror().addBox(-3.0F, 10.0F, -3.0F, 6.0F, 3.0F, 6.0F), PartPose.offset(3.5F, -24.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(148, 0).mirror().addBox(-2.5F, 0.0F, -2.5F, 5.0F, 10.0F, 5.0F)
                .texOffs(86, 23).mirror().addBox(-3.0F, 9.0F, -4.5F, 6.0F, 3.0F, 7.0F), PartPose.offset(0.0F, 12.0F, 0.0F));

        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(24, 23).addBox(-6.0F, -4.0F, -3.5F, 12.0F, 5.0F, 7.0F)
                .texOffs(158, 37).addBox(-5.0F, -3.0F, -4.5F, 3.0F, 3.0F, 1.0F), PartPose.offset(0.0F, -24.0F, 0.0F));

        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-6.5F, -14.0F, -4.5F, 13.0F, 14.0F, 9.0F)
                .texOffs(184, 0).addBox(-7.5F, -15.0F, -5.0F, 15.0F, 4.0F, 10.0F)
                .texOffs(112, 23).addBox(-4.5F, -11.5F, -5.5F, 9.0F, 9.0F, 1.0F)
                .texOffs(148, 37).addBox(-5.5F, -4.0F, -5.0F, 4.0F, 3.0F, 1.0F)
                .texOffs(118, 37).addBox(2.0F, -6.0F, -5.0F, 3.0F, 4.0F, 1.0F)
                .texOffs(132, 23).addBox(-6.5F, -11.0F, -5.5F, 2.0F, 9.0F, 1.0F)
                .texOffs(138, 23).addBox(4.5F, -11.0F, -5.5F, 2.0F, 9.0F, 1.0F)
                .texOffs(190, 37).addBox(-6.5F, -9.0F, -6.5F, 2.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.2F, 0.0F, 0.0F));
        torso.addOrReplaceChild("tank", CubeListBuilder.create()
                .texOffs(0, 23).addBox(-4.0F, -11.0F, 0.0F, 3.0F, 11.0F, 3.0F)
                .texOffs(12, 23).addBox(1.0F, -11.0F, 0.0F, 3.0F, 11.0F, 3.0F)
                .texOffs(24, 37).addBox(-4.5F, -13.0F, -0.5F, 9.0F, 2.0F, 4.0F)
                .texOffs(110, 37).addBox(-1.0F, -16.0F, 0.5F, 2.0F, 4.0F, 2.0F)
                .texOffs(50, 37).addBox(-4.5F, -2.0F, -0.5F, 9.0F, 2.0F, 4.0F)
                .texOffs(166, 37).addBox(-1.0F, -8.0F, 1.0F, 2.0F, 2.0F, 2.0F), PartPose.offset(0.0F, -2.0F, 4.5F));

        torso.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(84, 0).addBox(-4.0F, -8.0F, -4.5F, 8.0F, 8.0F, 8.0F)
                .texOffs(134, 37).addBox(-3.0F, -6.0F, -5.0F, 6.0F, 3.0F, 1.0F)
                .texOffs(76, 37).addBox(-1.5F, -3.0F, -7.0F, 3.0F, 3.0F, 3.0F)
                .texOffs(174, 37).addBox(-4.5F, -3.0F, -5.5F, 2.0F, 2.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -15.0F, -1.0F, -0.2F, 0.0F, 0.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(64, 0).addBox(-4.0F, -2.0F, -2.5F, 5.0F, 12.0F, 5.0F)
                .texOffs(168, 23).addBox(-4.5F, -2.5F, -3.0F, 6.0F, 3.0F, 6.0F), PartPose.offsetAndRotation(-7.5F, -12.5F, 0.0F, 0.0F, 0.0F, 0.12F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(168, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 11.0F, 4.0F)
                .texOffs(192, 23).addBox(-2.5F, 10.0F, -2.5F, 5.0F, 4.0F, 5.0F)
                .texOffs(212, 23).addBox(-3.0F, 8.0F, -3.0F, 6.0F, 2.0F, 6.0F), PartPose.offsetAndRotation(-1.5F, 10.0F, 0.0F, -0.25F, 0.0F, 0.0F));
        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(64, 0).mirror().addBox(-1.0F, -2.0F, -2.5F, 5.0F, 12.0F, 5.0F)
                .texOffs(168, 23).mirror().addBox(-1.5F, -2.5F, -3.0F, 6.0F, 3.0F, 6.0F), PartPose.offsetAndRotation(7.5F, -12.5F, 0.0F, 0.0F, 0.0F, -0.12F));
        PartDefinition leftForearm = leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(234, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                .texOffs(62, 23).addBox(-3.0F, 5.0F, -3.0F, 6.0F, 5.0F, 6.0F), PartPose.offsetAndRotation(1.5F, 10.0F, 0.0F, -0.25F, 0.0F, 0.0F));
        leftForearm.addOrReplaceChild("sludge", CubeListBuilder.create()
                .texOffs(116, 0).addBox(-4.0F, 0.0F, -4.0F, 8.0F, 7.0F, 8.0F)
                .texOffs(0, 37).addBox(-3.0F, 7.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(126, 37).addBox(-1.0F, 9.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(88, 37).addBox(2.5F, 1.0F, -5.0F, 3.0F, 3.0F, 3.0F)
                .texOffs(100, 37).addBox(-5.0F, 3.0F, 0.0F, 2.0F, 3.0F, 3.0F)
                .texOffs(182, 37).addBox(1.0F, 8.0F, 1.0F, 2.0F, 2.0F, 2.0F), PartPose.offset(0.0F, 9.0F, 0.0F));

        return LayerDefinition.create(mesh, 256, 128);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Meltdown entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.5F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;

        gait.legs(rightLeg, leftLeg);
        rightShin.xRot = Math.max(0.0F, -swing) * 0.6F * amount;
        leftShin.xRot = Math.max(0.0F, swing) * 0.6F * amount;
        hips.y += Math.abs(Mth.cos(gait.step())) * 1.2F * amount;
        hips.zRot = swing * 0.07F * amount;
        torso.zRot = -swing * 0.08F * amount;
        torso.xRot += Mth.sin(ageInTicks * 0.06F + seed) * 0.03F;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.7F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.5F;
        head.zRot = Mth.sin(ageInTicks * 0.05F + seed) * 0.08F;

        rightArm.xRot = -swing * 0.45F * amount;
        leftArm.xRot = swing * 0.45F * amount;
        rightArm.zRot += Mth.sin(ageInTicks * 0.07F + seed) * 0.03F;
        leftArm.zRot -= Mth.sin(ageInTicks * 0.07F + seed + 1.0F) * 0.03F;
        rightForearm.xRot -= Math.max(0.0F, swing) * 0.3F * amount;
        float drip = Mth.sin(ageInTicks * 0.12F + seed) * 0.04F;
        sludge.xScale = 1.0F + drip;
        sludge.zScale = 1.0F + drip;
        sludge.yScale = 1.0F - drip * 0.5F;
        tank.xRot = Mth.sin(ageInTicks * 0.08F) * 0.02F;

        byte action = entity.getAction();
        float t = entity.actionProgress(partial);
        if (action == Meltdown.ACTION_LOB) {
            float wind = t < 0.6F ? Anim.smooth(t / 0.6F) : 1.0F - Anim.smooth((t - 0.6F) / 0.4F);
            float throwing = t < 0.6F ? 0.0F : Mth.sin((t - 0.6F) / 0.4F * Mth.PI);
            leftArm.xRot = -2.6F * wind + throwing * 0.6F - 0.8F * throwing;
            leftArm.zRot = -0.12F + 0.2F * wind;
            leftForearm.xRot = -0.25F - 0.55F * wind;
            torso.yRot = -0.4F * wind + 0.5F * throwing;
            torso.xRot -= 0.2F * wind - 0.4F * throwing;
            sludge.xScale += wind * 0.4F;
            sludge.yScale += wind * 0.4F;
            sludge.zScale += wind * 0.4F;
        } else if (action == Meltdown.ACTION_VENT) {
            float build = Anim.smooth(Math.min(1.0F, t * 2.0F));
            float burst = t > 0.5F ? Mth.sin((t - 0.5F) * 2.0F * Mth.PI) : 0.0F;
            torso.xRot -= 0.3F * build - 0.5F * burst;
            head.xRot -= 0.35F * build;
            rightArm.zRot += 0.9F * build;
            leftArm.zRot -= 0.9F * build;
            rightArm.xRot -= 0.4F * build;
            leftArm.xRot -= 0.4F * build;
            tank.xScale = 1.0F + 0.12F * build + Mth.sin(ageInTicks * 2.2F) * 0.04F * build;
            tank.zScale = tank.xScale;
            hips.y += burst * 2.0F;
            float shake = Mth.sin(ageInTicks * 3.0F) * build * 0.04F;
            torso.zRot += shake;
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot = -2.4F + strike * 2.4F;
            rightForearm.xRot = -0.3F;
            torso.xRot += strike * 0.3F;
            torso.yRot = 0.25F * strike;
        }
    }
}
