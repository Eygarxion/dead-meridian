package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class AbominationModel extends HierarchicalModel<Abomination> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("abomination"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart torso;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart rightHand;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart leftLeg;

    public AbominationModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        torso = body.getChild("torso");
        head = torso.getChild("head");
        jaw = head.getChild("jaw");
        rightArm = torso.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        rightHand = rightForearm.getChild("right_hand");
        leftArm = torso.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = root.getChild("right_leg");
        leftLeg = root.getChild("left_leg");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(74, 29).addBox(-3.5F, 0.0F, -3.5F, 7.0F, 9.0F, 7.0F), PartPose.offset(-5.0F, -14.0F, 2.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(0, 86).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                .texOffs(68, 104).addBox(-3.5F, 4.0F, -4.5F, 7.0F, 1.0F, 3.0F), PartPose.offset(0.0F, 9.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(74, 29).mirror().addBox(-3.5F, 0.0F, -3.5F, 7.0F, 9.0F, 7.0F), PartPose.offset(5.0F, -14.0F, 2.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(0, 86).mirror().addBox(-3.0F, 0.0F, -3.0F, 6.0F, 5.0F, 6.0F)
                .texOffs(68, 104).mirror().addBox(-3.5F, 4.0F, -4.5F, 7.0F, 1.0F, 3.0F), PartPose.offset(0.0F, 9.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 45).addBox(-7.0F, -4.0F, -4.0F, 14.0F, 6.0F, 9.0F), PartPose.offset(0.0F, -14.0F, 2.0F));

        PartDefinition torso = body.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-10.0F, -17.0F, -6.0F, 20.0F, 17.0F, 12.0F)
                .texOffs(24, 86).addBox(-8.0F, -8.0F, -7.5F, 16.0F, 8.0F, 2.0F)
                .texOffs(60, 86).addBox(-8.0F, -15.0F, -8.0F, 7.0F, 7.0F, 3.0F)
                .texOffs(80, 86).addBox(3.0F, -12.0F, -7.5F, 5.0F, 6.0F, 2.0F)
                .texOffs(64, 0).addBox(-12.0F, -19.0F, -5.0F, 9.0F, 6.0F, 10.0F)
                .texOffs(0, 29).addBox(3.0F, -19.0F, -5.0F, 9.0F, 6.0F, 10.0F)
                .texOffs(110, 97).addBox(-1.5F, -16.0F, 6.0F, 3.0F, 2.0F, 3.0F)
                .texOffs(0, 104).addBox(-1.5F, -12.5F, 6.0F, 3.0F, 2.0F, 3.0F)
                .texOffs(12, 104).addBox(-1.5F, -9.0F, 6.0F, 3.0F, 2.0F, 3.0F)
                .texOffs(24, 104).addBox(-1.5F, -5.5F, 6.0F, 3.0F, 2.0F, 3.0F)
                .texOffs(60, 97).addBox(-7.0F, -15.0F, 5.0F, 2.0F, 5.0F, 2.0F)
                .texOffs(94, 97).addBox(5.0F, -14.0F, 5.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(36, 104).addBox(-9.0F, -21.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(102, 97).addBox(8.0F, -22.0F, 0.0F, 2.0F, 4.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.55F, 0.0F, 0.0F));

        PartDefinition head = torso.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(38, 29).addBox(-4.5F, -7.0F, -7.0F, 9.0F, 7.0F, 9.0F)
                .texOffs(44, 104).addBox(-5.0F, -6.0F, -7.5F, 10.0F, 2.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -15.0F, -5.0F, -0.55F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(64, 74).addBox(-4.0F, 0.0F, -6.5F, 8.0F, 3.0F, 8.0F)
                .texOffs(8, 109).addBox(-3.5F, -2.0F, -6.0F, 1.0F, 2.0F, 1.0F)
                .texOffs(12, 109).addBox(2.5F, -2.0F, -6.0F, 1.0F, 2.0F, 1.0F), PartPose.offsetAndRotation(0.0F, 0.0F, 0.0F, 0.15F, 0.0F, 0.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(46, 45).addBox(-5.5F, -3.0F, -5.0F, 10.0F, 5.0F, 10.0F)
                .texOffs(86, 45).addBox(-4.5F, 2.0F, -4.5F, 9.0F, 6.0F, 9.0F)
                .texOffs(0, 74).addBox(-4.0F, 8.0F, -4.0F, 8.0F, 4.0F, 8.0F)
                .texOffs(28, 97).addBox(-3.0F, 3.0F, -6.5F, 6.0F, 5.0F, 2.0F)
                .texOffs(88, 104).addBox(-2.0F, 4.0F, -7.5F, 4.0F, 3.0F, 1.0F)
                .texOffs(44, 97).addBox(-3.5F, 2.0F, 4.5F, 7.0F, 6.0F, 1.0F)
                .texOffs(36, 60).addBox(-6.5F, -2.0F, -4.0F, 1.0F, 5.0F, 8.0F), PartPose.offsetAndRotation(-12.0F, -15.0F, -1.0F, -0.5F, 0.0F, 0.15F));
        PartDefinition rightForearm = rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(0, 60).addBox(-4.5F, 0.0F, -4.5F, 9.0F, 5.0F, 9.0F)
                .texOffs(32, 74).addBox(-4.0F, 5.0F, -4.0F, 8.0F, 4.0F, 8.0F)
                .texOffs(96, 74).addBox(-3.5F, 9.0F, -3.5F, 7.0F, 4.0F, 7.0F)
                .texOffs(54, 60).addBox(-5.5F, 1.0F, -3.5F, 1.0F, 6.0F, 7.0F)
                .texOffs(68, 97).addBox(-3.5F, 1.0F, -5.5F, 7.0F, 5.0F, 1.0F)
                .texOffs(94, 86).addBox(-1.0F, 2.0F, 4.5F, 2.0F, 6.0F, 2.0F), PartPose.offsetAndRotation(-1.0F, 10.0F, 0.0F, -0.4F, 0.0F, 0.0F));
        rightForearm.addOrReplaceChild("right_hand", CubeListBuilder.create()
                .texOffs(70, 60).addBox(-4.5F, 0.0F, -4.0F, 9.0F, 4.0F, 8.0F)
                .texOffs(98, 104).addBox(-4.5F, 3.0F, -4.5F, 2.0F, 2.0F, 2.0F)
                .texOffs(106, 104).addBox(-2.25F, 3.0F, -4.75F, 2.0F, 2.0F, 2.0F)
                .texOffs(114, 104).addBox(0.25F, 3.0F, -4.75F, 2.0F, 2.0F, 2.0F)
                .texOffs(0, 109).addBox(2.5F, 3.0F, -4.5F, 2.0F, 2.0F, 2.0F)
                .texOffs(0, 97).addBox(-4.0F, 4.0F, -2.5F, 8.0F, 1.0F, 6.0F)
                .texOffs(84, 97).addBox(4.0F, 1.5F, -1.0F, 2.0F, 3.0F, 3.0F), PartPose.offset(0.0F, 13.0F, 0.0F));

        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(46, 45).mirror().addBox(-4.5F, -3.0F, -5.0F, 10.0F, 5.0F, 10.0F)
                .texOffs(86, 45).mirror().addBox(-4.5F, 2.0F, -4.5F, 9.0F, 6.0F, 9.0F)
                .texOffs(0, 74).mirror().addBox(-4.0F, 8.0F, -4.0F, 8.0F, 4.0F, 8.0F)
                .texOffs(28, 97).mirror().addBox(-3.0F, 3.0F, -6.5F, 6.0F, 5.0F, 2.0F)
                .texOffs(88, 104).mirror().addBox(-2.0F, 4.0F, -7.5F, 4.0F, 3.0F, 1.0F)
                .texOffs(44, 97).mirror().addBox(-3.5F, 2.0F, 4.5F, 7.0F, 6.0F, 1.0F)
                .texOffs(36, 60).mirror().addBox(5.5F, -2.0F, -4.0F, 1.0F, 5.0F, 8.0F), PartPose.offsetAndRotation(12.0F, -15.0F, -1.0F, -0.5F, 0.0F, -0.15F));
        PartDefinition leftForearm = leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(0, 60).mirror().addBox(-4.5F, 0.0F, -4.5F, 9.0F, 5.0F, 9.0F)
                .texOffs(32, 74).mirror().addBox(-4.0F, 5.0F, -4.0F, 8.0F, 4.0F, 8.0F)
                .texOffs(96, 74).mirror().addBox(-3.5F, 9.0F, -3.5F, 7.0F, 4.0F, 7.0F)
                .texOffs(54, 60).mirror().addBox(4.5F, 1.0F, -3.5F, 1.0F, 6.0F, 7.0F)
                .texOffs(68, 97).mirror().addBox(-3.5F, 1.0F, -5.5F, 7.0F, 5.0F, 1.0F)
                .texOffs(94, 86).mirror().addBox(-1.0F, 2.0F, 4.5F, 2.0F, 6.0F, 2.0F), PartPose.offsetAndRotation(1.0F, 10.0F, 0.0F, -0.4F, 0.0F, 0.0F));
        leftForearm.addOrReplaceChild("left_hand", CubeListBuilder.create()
                .texOffs(70, 60).mirror().addBox(-4.5F, 0.0F, -4.0F, 9.0F, 4.0F, 8.0F)
                .texOffs(98, 104).mirror().addBox(-4.5F, 3.0F, -4.5F, 2.0F, 2.0F, 2.0F)
                .texOffs(106, 104).mirror().addBox(-2.25F, 3.0F, -4.75F, 2.0F, 2.0F, 2.0F)
                .texOffs(114, 104).mirror().addBox(0.25F, 3.0F, -4.75F, 2.0F, 2.0F, 2.0F)
                .texOffs(0, 109).mirror().addBox(2.5F, 3.0F, -4.5F, 2.0F, 2.0F, 2.0F)
                .texOffs(0, 97).mirror().addBox(-4.0F, 4.0F, -2.5F, 8.0F, 1.0F, 6.0F)
                .texOffs(84, 97).mirror().addBox(-6.0F, 1.5F, -1.0F, 2.0F, 3.0F, 3.0F), PartPose.offset(0.0F, 13.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    public void translateToRightHand(PoseStack poseStack) {
        root.translateAndRotate(poseStack);
        body.translateAndRotate(poseStack);
        torso.translateAndRotate(poseStack);
        rightArm.translateAndRotate(poseStack);
        rightForearm.translateAndRotate(poseStack);
        rightHand.translateAndRotate(poseStack);
    }

    @Override
    public void setupAnim(Abomination entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        float amount = Math.min(limbSwingAmount * 1.4F, 1.0F);
        float step = limbSwing * 0.45F;
        float swing = Mth.cos(step);
        float breath = Mth.sin(ageInTicks * 0.08F);

        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.7F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.6F;
        torso.xRot += breath * 0.03F;
        torso.zRot = swing * 0.07F * amount;
        body.y -= Math.abs(Mth.sin(step)) * 1.2F * amount;
        jaw.xRot += (breath * 0.5F + 0.5F) * 0.08F;

        rightLeg.xRot = swing * 0.6F * amount;
        leftLeg.xRot = -swing * 0.6F * amount;
        rightArm.xRot -= swing * 0.55F * amount;
        leftArm.xRot += swing * 0.55F * amount;
        rightForearm.xRot -= Math.max(0.0F, swing) * 0.3F * amount;
        leftForearm.xRot -= Math.max(0.0F, -swing) * 0.3F * amount;

        float slam = Anim.elapsed(entity.slamAnimation, ageInTicks);
        if (slam >= 0.0F) {
            float lift = Anim.window(slam, 0.0F, 0.35F);
            float strike = Anim.window(slam, 0.38F, 0.5F);
            float arm = Mth.lerp(strike, Mth.lerp(lift, rightArm.xRot, -2.7F), 0.15F);
            rightArm.xRot = arm;
            leftArm.xRot = arm;
            rightForearm.xRot = Mth.lerp(lift, rightForearm.xRot, -0.5F) * (1.0F - strike);
            leftForearm.xRot = rightForearm.xRot;
            torso.xRot += -0.25F * lift * (1.0F - strike) + 0.3F * strike;
            jaw.xRot += 0.5F * lift;
        }

        float grab = Anim.elapsed(entity.grabAnimation, ageInTicks);
        if (grab >= 0.0F) {
            float reach = Anim.window(grab, 0.0F, 0.25F);
            float raise = Anim.window(grab, 0.3F, 0.7F);
            float hurl = Anim.window(grab, 1.75F, 1.9F);
            Anim.blendRotation(rightArm, -1.7F, 0.0F, 0.15F, reach);
            Anim.blendRotation(rightArm, -2.6F, -0.2F, 0.15F, raise);
            Anim.blendRotation(rightArm, -0.4F, 0.7F, 0.1F, hurl);
            Anim.blendX(rightForearm, -0.7F, raise * (1.0F - hurl));
            torso.yRot = -0.35F * raise + 0.6F * hurl;
            torso.xRot -= 0.2F * raise;
            jaw.xRot += 0.45F * raise;
        }

        float rip = Anim.elapsed(entity.ripAnimation, ageInTicks);
        if (rip >= 0.0F) {
            float bend = Anim.window(rip, 0.0F, 0.5F);
            float lift = Anim.window(rip, 0.55F, 1.0F);
            float hurl = Anim.window(rip, 1.42F, 1.55F);
            torso.xRot += 0.5F * bend * (1.0F - lift) - 0.25F * lift + 0.45F * hurl;
            float arms = Mth.lerp(hurl, Mth.lerp(lift, Mth.lerp(bend, rightArm.xRot, 0.2F), -2.9F), -0.7F);
            rightArm.xRot = arms;
            leftArm.xRot = arms;
            rightArm.zRot = Mth.lerp(lift, rightArm.zRot, -0.25F);
            leftArm.zRot = Mth.lerp(lift, leftArm.zRot, 0.25F);
            rightForearm.xRot = Mth.lerp(lift, rightForearm.xRot, -0.35F);
            leftForearm.xRot = rightForearm.xRot;
        }

        float roar = Anim.elapsed(entity.roarAnimation, ageInTicks);
        if (roar >= 0.0F) {
            float up = Anim.window(roar, 0.0F, 0.35F) * (1.0F - Anim.window(roar, 1.4F, 1.7F));
            float tremble = Mth.sin(ageInTicks * 3.7F) * 0.04F * up;
            torso.xRot -= 0.45F * up;
            head.xRot -= 0.5F * up;
            jaw.xRot += 0.75F * up + tremble;
            Anim.blendRotation(rightArm, -0.7F, 0.0F, 0.95F + tremble, up);
            Anim.blendRotation(leftArm, -0.7F, 0.0F, -0.95F - tremble, up);
            head.zRot += tremble;
        }

        float quake = Anim.elapsed(entity.quakeAnimation, ageInTicks);
        if (quake >= 0.0F) {
            float raise = Anim.window(quake, 0.0F, 0.8F);
            float strike = Anim.window(quake, 0.95F, 1.12F);
            float recover = Anim.window(quake, 1.5F, 2.0F);
            float up = raise * (1.0F - strike);
            float down = strike * (1.0F - recover);
            float arms = Mth.lerp(down, Mth.lerp(up, rightArm.xRot, -3.0F), -2.4F);
            rightArm.xRot = arms;
            leftArm.xRot = arms;
            rightArm.zRot = Mth.lerp(up, rightArm.zRot, -0.35F);
            leftArm.zRot = Mth.lerp(up, leftArm.zRot, 0.35F);
            rightForearm.xRot = Mth.lerp(up, rightForearm.xRot, -0.6F) * (1.0F - down);
            leftForearm.xRot = rightForearm.xRot;
            torso.xRot += -0.35F * up + 0.75F * down;
            body.y += 3.0F * down;
            head.xRot -= 0.3F * up;
            jaw.xRot += 0.7F * up + 0.3F * down;
        }
    }
}
