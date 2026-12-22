package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Snare;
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


public class SnareModel extends HierarchicalModel<Snare> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("snare"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart torso;
    private final ModelPart neck;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart rightCheek;
    private final ModelPart leftCheek;
    private final ModelPart tongue;
    private final ModelPart tongueTip;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;
    private final ModelPart strands;

    public SnareModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        torso = hips.getChild("torso");
        strands = torso.getChild("strands");
        neck = torso.getChild("neck");
        head = neck.getChild("head");
        jaw = head.getChild("jaw");
        rightCheek = head.getChild("right_cheek");
        leftCheek = head.getChild("left_cheek");
        tongue = head.getChild("tongue");
        tongueTip = tongue.getChild("tongue_tip");
        rightArm = torso.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = torso.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = root.getChild("right_leg");
        rightShin = rightLeg.getChild("right_shin");
        leftLeg = root.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(16, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(96, 13).addBox(-1.5F, 8.5F, -2.0F, 3.0F, 2.0F, 3.0F), PartPose.offset(-2.0F, -20.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(16, 20).addBox(-1.0F, 9.0F, -3.0F, 2.0F, 1.0F, 3.0F)
                .texOffs(84, 20).addBox(-0.5F, 9.0F, -4.0F, 1.0F, 1.0F, 1.0F), PartPose.offset(0.0F, 10.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(16, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(96, 13).mirror().addBox(-1.5F, 8.5F, -2.0F, 3.0F, 2.0F, 3.0F), PartPose.offset(2.0F, -20.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(24, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(16, 20).mirror().addBox(-1.0F, 9.0F, -3.0F, 2.0F, 1.0F, 3.0F)
                .texOffs(84, 20).mirror().addBox(-0.5F, 9.0F, -4.0F, 1.0F, 1.0F, 1.0F), PartPose.offset(0.0F, 10.0F, 0.0F));

        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(0, 13).addBox(-3.0F, -3.0F, -2.0F, 6.0F, 3.0F, 4.0F)
                .texOffs(80, 0).addBox(-3.5F, -1.0F, -2.5F, 7.0F, 3.0F, 5.0F), PartPose.offset(0.0F, -20.0F, 0.0F));

        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(104, 0).addBox(-2.0F, -5.0F, -1.5F, 4.0F, 5.0F, 3.0F)
                .texOffs(50, 0).addBox(-3.5F, -12.0F, -1.5F, 7.0F, 7.0F, 3.0F)
                .texOffs(20, 13).addBox(-3.5F, -12.0F, -2.5F, 2.0F, 6.0F, 1.0F)
                .texOffs(26, 13).addBox(1.5F, -12.0F, -2.5F, 2.0F, 6.0F, 1.0F)
                .texOffs(32, 13).addBox(-4.5F, -12.5F, -2.0F, 3.0F, 2.0F, 4.0F)
                .texOffs(46, 13).addBox(1.5F, -12.5F, -2.0F, 3.0F, 2.0F, 4.0F)
                .texOffs(88, 20).addBox(-0.5F, -11.5F, 2.0F, 1.0F, 1.0F, 1.0F)
                .texOffs(92, 20).addBox(-0.5F, -8.5F, 2.0F, 1.0F, 1.0F, 1.0F)
                .texOffs(96, 20).addBox(-0.5F, -4.0F, 1.5F, 1.0F, 1.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.2F, 0.0F, 0.0F));
        torso.addOrReplaceChild("strands", CubeListBuilder.create()
                .texOffs(88, 13).addBox(-0.5F, 0.0F, -0.5F, 1.0F, 5.0F, 1.0F)
                .texOffs(48, 20).addBox(-1.0F, 0.0F, 0.0F, 1.0F, 3.0F, 1.0F)
                .texOffs(118, 13).addBox(0.5F, 0.0F, -0.2F, 1.0F, 4.0F, 1.0F), PartPose.offset(0.0F, -6.0F, -2.0F));

        PartDefinition neck = torso.addOrReplaceChild("neck", CubeListBuilder.create()
                .texOffs(118, 0).addBox(-1.0F, -6.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(70, 20).addBox(-1.5F, -4.5F, -0.5F, 3.0F, 1.0F, 2.0F)
                .texOffs(122, 13).addBox(-0.5F, -5.0F, 1.0F, 1.0F, 4.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -12.0F, 0.0F, 0.4F, 0.0F, 0.0F));
        PartDefinition head = neck.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-2.0F, -6.0F, -3.0F, 4.0F, 6.0F, 5.0F)
                .texOffs(60, 13).addBox(-1.5F, -8.0F, -1.0F, 3.0F, 2.0F, 4.0F)
                .texOffs(56, 20).addBox(-2.5F, -5.0F, -3.5F, 5.0F, 1.0F, 2.0F)
                .texOffs(42, 20).addBox(-1.0F, -7.0F, 2.0F, 2.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -6.0F, 0.0F, -0.5F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(74, 13).addBox(-1.5F, 0.0F, -3.5F, 3.0F, 2.0F, 4.0F)
                .texOffs(80, 20).addBox(-0.5F, 2.0F, -3.0F, 1.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -0.5F, -0.5F));
        head.addOrReplaceChild("right_cheek", CubeListBuilder.create()
                .texOffs(70, 0).addBox(-1.0F, 0.0F, -4.0F, 1.0F, 5.0F, 4.0F), PartPose.offset(-2.0F, -4.0F, 0.0F));
        head.addOrReplaceChild("left_cheek", CubeListBuilder.create()
                .texOffs(70, 0).mirror().addBox(0.0F, 0.0F, -4.0F, 1.0F, 5.0F, 4.0F), PartPose.offset(2.0F, -4.0F, 0.0F));
        PartDefinition tongue = head.addOrReplaceChild("tongue", CubeListBuilder.create()
                .texOffs(26, 20).addBox(-0.5F, -0.5F, -3.0F, 1.0F, 1.0F, 3.0F), PartPose.offset(0.0F, -1.5F, -1.0F));
        tongue.addOrReplaceChild("tongue_tip", CubeListBuilder.create()
                .texOffs(34, 20).addBox(-1.0F, -1.0F, -2.0F, 2.0F, 2.0F, 2.0F), PartPose.offset(0.0F, 0.0F, -3.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -1.0F, -1.0F, 2.0F, 11.0F, 2.0F)
                .texOffs(108, 13).addBox(-1.5F, 9.0F, -1.5F, 2.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(-4.5F, -11.5F, 0.0F, 0.0F, 0.0F, 0.1F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(8, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 11.0F, 2.0F)
                .texOffs(4, 20).addBox(-1.5F, 11.0F, -1.5F, 3.0F, 1.0F, 3.0F)
                .texOffs(0, 20).addBox(-1.5F, 12.0F, -1.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(92, 13).addBox(0.5F, 12.0F, -1.5F, 1.0F, 5.0F, 1.0F)
                .texOffs(52, 20).addBox(-0.5F, 12.0F, 0.5F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(-0.5F, 10.0F, 0.0F, -0.15F, 0.0F, 0.0F));
        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(0, 0).mirror().addBox(-0.5F, -1.0F, -1.0F, 2.0F, 11.0F, 2.0F)
                .texOffs(108, 13).mirror().addBox(-0.5F, 9.0F, -1.5F, 2.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(4.5F, -11.5F, 0.0F, 0.0F, 0.0F, -0.1F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(8, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 11.0F, 2.0F)
                .texOffs(4, 20).mirror().addBox(-1.5F, 11.0F, -1.5F, 3.0F, 1.0F, 3.0F)
                .texOffs(0, 20).mirror().addBox(-1.5F, 12.0F, -1.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(92, 13).mirror().addBox(0.5F, 12.0F, -1.5F, 1.0F, 5.0F, 1.0F)
                .texOffs(52, 20).mirror().addBox(-0.5F, 12.0F, 0.5F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.5F, 10.0F, 0.0F, -0.15F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    public void tongueTip(PoseStack poseStack) {
        root.translateAndRotate(poseStack);
        hips.translateAndRotate(poseStack);
        torso.translateAndRotate(poseStack);
        neck.translateAndRotate(poseStack);
        head.translateAndRotate(poseStack);
        tongue.translateAndRotate(poseStack);
        tongueTip.translateAndRotate(poseStack);
        poseStack.translate(0.0F, 0.0F, -1.5F / 16.0F);
    }

    @Override
    public void setupAnim(Snare entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.7F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;

        gait.legs(rightLeg, leftLeg);
        rightShin.xRot = Math.max(0.0F, -swing) * 0.9F * amount + 0.08F;
        leftShin.xRot = Math.max(0.0F, swing) * 0.9F * amount + 0.08F;
        hips.y += gait.bob() * 1.2F;
        hips.zRot = swing * 0.05F * amount;
        torso.zRot = -swing * 0.1F * amount + Mth.sin(ageInTicks * 0.05F + seed) * 0.05F;
        torso.xRot += Mth.sin(ageInTicks * 0.08F + seed) * 0.04F;

        neck.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.4F;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.6F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.8F;
        head.zRot = Mth.sin(ageInTicks * 0.04F + seed) * 0.25F + 0.15F;
        float breathe = Mth.sin(ageInTicks * 0.11F + seed);
        jaw.xRot = 0.2F + breathe * 0.08F;
        rightCheek.zRot = 0.05F + Math.max(0.0F, breathe) * 0.06F;
        leftCheek.zRot = -0.05F - Math.max(0.0F, breathe) * 0.06F;
        tongue.xRot = 0.15F + breathe * 0.05F;
        tongue.zScale = 0.6F;
        tongueTip.zScale = 1.0F / tongue.zScale;
        strands.xRot = Mth.sin(ageInTicks * 0.09F + seed) * 0.12F + amount * swing * 0.2F;
        strands.zRot = Mth.cos(ageInTicks * 0.07F + seed) * 0.08F;

        rightArm.xRot = -swing * 0.5F * amount + Mth.sin(ageInTicks * 0.06F + seed) * 0.05F;
        leftArm.xRot = swing * 0.5F * amount + Mth.sin(ageInTicks * 0.06F + seed + 2.0F) * 0.05F;
        rightArm.zRot += Mth.sin(ageInTicks * 0.05F + seed) * 0.04F;
        leftArm.zRot -= Mth.sin(ageInTicks * 0.05F + seed + 1.0F) * 0.04F;
        rightForearm.xRot -= 0.15F + Math.max(0.0F, swing) * 0.3F * amount;
        leftForearm.xRot -= 0.15F + Math.max(0.0F, -swing) * 0.3F * amount;

        float climb = entity.climb(partial);
        if (climb > 0.0F) {
            float reach = Mth.sin(ageInTicks * 0.5F);
            Anim.blendX(rightArm, -2.6F + reach * 0.4F, climb);
            Anim.blendX(leftArm, -2.6F - reach * 0.4F, climb);
            Anim.blendX(rightForearm, -0.3F, climb);
            Anim.blendX(leftForearm, -0.3F, climb);
            Anim.blendX(rightLeg, -0.5F - reach * 0.4F, climb);
            Anim.blendX(leftLeg, -0.5F + reach * 0.4F, climb);
            torso.xRot -= 0.2F * climb;
        }

        float aim = entity.aim(partial);
        if (aim > 0.0F) {
            float quiver = Mth.sin(ageInTicks * 1.7F) * aim;
            torso.xRot -= aim * 0.35F;
            neck.xRot -= aim * 0.5F;
            head.xRot += aim * 0.25F;
            head.zRot *= 1.0F - aim;
            jaw.xRot += aim * 0.7F;
            rightCheek.zRot += aim * 0.55F + quiver * 0.04F;
            leftCheek.zRot -= aim * 0.55F + quiver * 0.04F;
            rightCheek.yRot = -aim * 0.3F;
            leftCheek.yRot = aim * 0.3F;
            tongue.zScale = 0.6F + aim * 0.8F;
            tongue.xRot = 0.15F * (1.0F - aim) + quiver * 0.05F;
            tongueTip.zScale = 1.0F / tongue.zScale;
            rightArm.zRot += aim * 0.6F;
            leftArm.zRot -= aim * 0.6F;
            rightArm.xRot -= aim * 0.3F;
            leftArm.xRot -= aim * 0.3F;
            torso.x += quiver * 0.2F;
        }

        float reach = entity.tongueOut(partial);
        if (reach > 0.0F) {
            float heave = Mth.sin(ageInTicks * 0.9F) * 0.5F + 0.5F;
            float pull = entity.pull(partial);
            jaw.xRot = Mth.lerp(reach, jaw.xRot, 0.95F);
            rightCheek.zRot = Mth.lerp(reach, rightCheek.zRot, 0.7F);
            leftCheek.zRot = Mth.lerp(reach, leftCheek.zRot, -0.7F);
            rightCheek.yRot = Mth.lerp(reach, rightCheek.yRot, -0.35F);
            leftCheek.yRot = Mth.lerp(reach, leftCheek.yRot, 0.35F);
            tongue.zScale = Mth.lerp(reach, tongue.zScale, 1.6F);
            tongue.xRot = 0.0F;
            tongueTip.zScale = 1.0F / tongue.zScale;
            neck.xRot -= 0.25F * reach;
            torso.xRot -= 0.3F * pull + heave * 0.2F * pull;
            rightArm.xRot = Mth.lerp(pull, rightArm.xRot, -1.1F - heave * 0.6F);
            leftArm.xRot = Mth.lerp(pull, leftArm.xRot, -1.1F - (1.0F - heave) * 0.6F);
            Anim.blendX(rightForearm, -1.2F, pull);
            Anim.blendX(leftForearm, -1.2F, pull);
            rightLeg.xRot -= 0.35F * pull;
            leftLeg.xRot += 0.25F * pull;
        }
    }
}
