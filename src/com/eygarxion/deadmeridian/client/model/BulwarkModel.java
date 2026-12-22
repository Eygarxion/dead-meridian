package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Bulwark;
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


public class BulwarkModel extends HierarchicalModel<Bulwark> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("bulwark"), "main");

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
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;

    public BulwarkModel(ModelPart model) {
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
        rightShin = rightLeg.getChild("right_shin");
        leftLeg = root.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(0, 27).addBox(-3.5F, 0.0F, -3.5F, 7.0F, 10.0F, 7.0F)
                .texOffs(26, 92).addBox(-5.5F, 1.5F, -2.0F, 2.0F, 5.0F, 4.0F)
                .texOffs(26, 101).addBox(-2.5F, 2.5F, -4.5F, 5.0F, 5.0F, 1.0F), PartPose.offset(-4.5F, -18.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(88, 58).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 6.0F, 6.0F)
                .texOffs(0, 108).addBox(-3.5F, -1.5F, -4.0F, 7.0F, 4.0F, 1.0F)
                .texOffs(46, 71).addBox(-3.5F, 5.0F, -4.5F, 7.0F, 3.0F, 8.0F)
                .texOffs(50, 113).addBox(-2.5F, -1.0F, -5.0F, 5.0F, 3.0F, 1.0F)
                .texOffs(80, 82).addBox(-3.5F, 3.0F, -3.5F, 7.0F, 2.0F, 7.0F)
                .texOffs(56, 117).addBox(-2.5F, 6.0F, -5.5F, 5.0F, 2.0F, 1.0F), PartPose.offset(0.0F, 10.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(0, 27).mirror().addBox(-3.5F, 0.0F, -3.5F, 7.0F, 10.0F, 7.0F)
                .texOffs(26, 92).mirror().addBox(3.5F, 1.5F, -2.0F, 2.0F, 5.0F, 4.0F)
                .texOffs(26, 101).mirror().addBox(-2.5F, 2.5F, -4.5F, 5.0F, 5.0F, 1.0F), PartPose.offset(4.5F, -18.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(88, 58).mirror().addBox(-3.0F, 0.0F, -3.0F, 6.0F, 6.0F, 6.0F)
                .texOffs(0, 108).mirror().addBox(-3.5F, -1.5F, -4.0F, 7.0F, 4.0F, 1.0F)
                .texOffs(46, 71).mirror().addBox(-3.5F, 5.0F, -4.5F, 7.0F, 3.0F, 8.0F)
                .texOffs(50, 113).mirror().addBox(-2.5F, -1.0F, -5.0F, 5.0F, 3.0F, 1.0F)
                .texOffs(80, 82).mirror().addBox(-3.5F, 3.0F, -3.5F, 7.0F, 2.0F, 7.0F)
                .texOffs(56, 117).mirror().addBox(-2.5F, 6.0F, -5.5F, 5.0F, 2.0F, 1.0F), PartPose.offset(0.0F, 10.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(32, 44).addBox(-6.5F, -3.0F, -4.0F, 13.0F, 5.0F, 8.0F)
                .texOffs(0, 71).addBox(-7.0F, -3.5F, -4.5F, 14.0F, 2.0F, 9.0F)
                .texOffs(62, 113).addBox(-6.0F, -3.0F, -5.5F, 3.0F, 3.0F, 1.0F)
                .texOffs(70, 113).addBox(3.0F, -3.0F, -5.5F, 3.0F, 3.0F, 1.0F)
                .texOffs(74, 82).addBox(-8.0F, -2.5F, 0.0F, 1.0F, 8.0F, 2.0F)
                .texOffs(36, 113).addBox(-3.0F, -3.0F, 4.5F, 6.0F, 3.0F, 1.0F), PartPose.offset(0.0F, -18.0F, 0.0F));

        PartDefinition torso = body.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(42, 0).addBox(-8.0F, -15.0F, -4.5F, 16.0F, 15.0F, 9.0F)
                .texOffs(28, 58).addBox(-7.0F, -14.0F, -5.5F, 14.0F, 11.0F, 1.0F)
                .texOffs(58, 58).addBox(-7.0F, -14.0F, 4.5F, 14.0F, 11.0F, 1.0F)
                .texOffs(0, 82).addBox(-9.0F, -16.5F, -3.5F, 18.0F, 3.0F, 7.0F)
                .texOffs(38, 92).addBox(-3.5F, -18.0F, -3.0F, 7.0F, 2.0F, 6.0F)
                .texOffs(54, 108).addBox(-5.0F, -3.0F, -5.5F, 10.0F, 3.0F, 1.0F)
                .texOffs(76, 108).addBox(-5.0F, -3.0F, 4.5F, 10.0F, 3.0F, 1.0F)
                .texOffs(30, 108).addBox(-6.0F, -8.0F, -6.5F, 3.0F, 4.0F, 1.0F)
                .texOffs(38, 108).addBox(-1.5F, -8.0F, -6.5F, 3.0F, 4.0F, 1.0F)
                .texOffs(46, 108).addBox(3.0F, -8.0F, -6.5F, 3.0F, 4.0F, 1.0F)
                .texOffs(74, 44).addBox(-7.0F, -17.0F, -5.5F, 3.0F, 2.0F, 11.0F)
                .texOffs(0, 58).addBox(4.0F, -17.0F, -5.5F, 3.0F, 2.0F, 11.0F)
                .texOffs(58, 101).addBox(4.5F, -16.0F, -6.5F, 2.0F, 4.0F, 2.0F)
                .texOffs(16, 108).addBox(-3.0F, -8.0F, 5.5F, 6.0F, 4.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.1F, 0.0F, 0.0F));

        PartDefinition head = torso.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 44).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 6.0F, 8.0F)
                .texOffs(52, 27).addBox(-4.5F, -9.5F, -4.5F, 9.0F, 5.0F, 9.0F)
                .texOffs(98, 108).addBox(-4.5F, -6.0F, -5.5F, 9.0F, 3.0F, 1.0F)
                .texOffs(0, 113).addBox(-4.5F, -4.5F, 3.5F, 9.0F, 3.0F, 1.0F)
                .texOffs(92, 101).addBox(-4.0F, -2.0F, 1.0F, 8.0F, 2.0F, 3.0F)
                .texOffs(84, 92).addBox(-5.5F, -6.0F, -2.0F, 1.0F, 4.0F, 4.0F)
                .texOffs(94, 92).addBox(4.5F, -6.0F, -2.0F, 1.0F, 4.0F, 4.0F)
                .texOffs(36, 117).addBox(-4.5F, -9.5F, -5.5F, 9.0F, 2.0F, 1.0F)
                .texOffs(64, 92).addBox(-1.5F, -10.5F, -3.5F, 3.0F, 1.0F, 7.0F), PartPose.offsetAndRotation(0.0F, -17.0F, -0.5F, -0.1F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(0, 101).addBox(-4.0F, 0.0F, -5.0F, 8.0F, 2.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -2.0F, 1.0F, 0.06F, 0.0F, 0.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(92, 0).addBox(-3.5F, -2.0F, -3.5F, 7.0F, 11.0F, 7.0F)
                .texOffs(88, 27).addBox(-4.5F, -3.5F, -4.5F, 8.0F, 5.0F, 9.0F)
                .texOffs(0, 92).addBox(-4.0F, -5.5F, -3.5F, 6.0F, 2.0F, 7.0F)
                .texOffs(104, 71).addBox(-5.5F, 0.5F, -4.0F, 2.0F, 3.0F, 8.0F), PartPose.offsetAndRotation(-11.0F, -13.0F, 0.0F, 0.0F, 0.0F, 0.12F));
        PartDefinition rightForearm = rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(28, 27).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 9.0F, 6.0F)
                .texOffs(76, 71).addBox(-3.5F, 3.0F, -3.5F, 7.0F, 4.0F, 7.0F), PartPose.offsetAndRotation(0.0F, 9.0F, 0.0F, -0.15F, 0.0F, 0.0F));
        rightForearm.addOrReplaceChild("right_hand", CubeListBuilder.create()
                .texOffs(50, 82).addBox(-3.0F, 0.0F, -3.0F, 6.0F, 4.0F, 6.0F)
                .texOffs(20, 113).addBox(-3.0F, 2.5F, -3.5F, 6.0F, 2.0F, 2.0F), PartPose.offset(0.0F, 9.0F, 0.0F));

        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(92, 0).mirror().addBox(-3.5F, -2.0F, -3.5F, 7.0F, 11.0F, 7.0F)
                .texOffs(88, 27).mirror().addBox(-3.5F, -3.5F, -4.5F, 8.0F, 5.0F, 9.0F)
                .texOffs(0, 92).mirror().addBox(-2.0F, -5.5F, -3.5F, 6.0F, 2.0F, 7.0F)
                .texOffs(104, 71).mirror().addBox(3.5F, 0.5F, -4.0F, 2.0F, 3.0F, 8.0F), PartPose.offsetAndRotation(11.0F, -13.0F, 0.0F, 0.0F, 0.4F, 0.0F));
        PartDefinition leftForearm = leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(28, 27).mirror().addBox(-3.0F, 0.0F, -3.0F, 6.0F, 9.0F, 6.0F)
                .texOffs(76, 71).mirror().addBox(-3.5F, 3.0F, -3.5F, 7.0F, 4.0F, 7.0F), PartPose.offsetAndRotation(0.0F, 9.0F, 0.0F, -1.62F, 0.0F, 0.0F));
        leftForearm.addOrReplaceChild("left_hand", CubeListBuilder.create()
                .texOffs(50, 82).mirror().addBox(-3.0F, 0.0F, -3.0F, 6.0F, 4.0F, 6.0F)
                .texOffs(20, 113).mirror().addBox(-3.0F, 2.5F, -3.5F, 6.0F, 2.0F, 2.0F), PartPose.offset(0.0F, 9.0F, 0.0F));

        leftForearm.addOrReplaceChild("shield", CubeListBuilder.create()
                .texOffs(12, 0).addBox(-7.0F, -12.5F, -1.0F, 14.0F, 25.0F, 1.0F)
                .texOffs(78, 113).addBox(-8.0F, -13.5F, -1.5F, 16.0F, 1.0F, 2.0F)
                .texOffs(0, 117).addBox(-8.0F, 12.5F, -1.5F, 16.0F, 1.0F, 2.0F)
                .texOffs(0, 0).addBox(-8.0F, -12.5F, -1.5F, 1.0F, 25.0F, 2.0F)
                .texOffs(6, 0).addBox(7.0F, -12.5F, -1.5F, 1.0F, 25.0F, 2.0F)
                .texOffs(66, 101).addBox(-6.0F, 6.5F, -1.5F, 12.0F, 4.0F, 1.0F)
                .texOffs(38, 101).addBox(-1.0F, -8.5F, 0.0F, 2.0F, 3.0F, 3.0F)
                .texOffs(48, 101).addBox(-6.0F, -8.5F, 0.0F, 2.0F, 3.0F, 3.0F), PartPose.offsetAndRotation(6.0F, 6.0F, 6.5F, 1.5708F, 0.0F, -1.5708F));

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
    public void setupAnim(Bulwark entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        float partial = ageInTicks - entity.tickCount;
        float guard = entity.guard(partial);
        float amount = Math.min(limbSwingAmount * 1.3F, 1.0F);
        float step = limbSwing * 0.42F;
        float swing = Mth.cos(step);
        float breath = Mth.sin(ageInTicks * 0.07F);

        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.7F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.5F;
        torso.xRot += breath * 0.025F;
        torso.zRot = swing * 0.05F * amount;
        body.y -= Math.abs(Mth.sin(step)) * 1.0F * amount;
        jaw.xRot += (breath * 0.5F + 0.5F) * 0.06F;

        rightLeg.xRot = swing * 0.55F * amount;
        leftLeg.xRot = -swing * 0.55F * amount;
        rightShin.xRot = Math.max(0.0F, -swing) * 0.5F * amount;
        leftShin.xRot = Math.max(0.0F, swing) * 0.5F * amount;
        rightArm.xRot -= swing * 0.5F * amount;
        leftArm.xRot += swing * 0.12F * amount;
        rightForearm.xRot -= Math.max(0.0F, swing) * 0.35F * amount;

        if (guard > 0.0F) {
            float stride = 1.0F - 0.4F * guard;
            rightLeg.xRot *= stride;
            leftLeg.xRot *= stride;
            brace(guard);
        }
        float charge = Anim.elapsed(entity.chargeAnimation, ageInTicks);
        if (charge >= 0.0F) {
            float lean = Anim.window(charge, 0.0F, 0.6F);
            float stomp = Mth.sin(Math.min(charge, 0.8F) * Mth.PI * 2.5F) * (1.0F - lean);
            torso.xRot += 0.45F * lean;
            head.xRot -= 0.35F * lean;
            body.y += 1.5F * lean;
            rightArm.xRot = Mth.lerp(lean, rightArm.xRot, -0.6F);
            leftArm.xRot -= 0.45F * lean;
            jaw.xRot += 0.6F * (1.0F - lean) + 0.2F * lean;
            rightLeg.xRot += stomp * 0.3F;
        }
        float stun = Anim.elapsed(entity.stunAnimation, ageInTicks);
        if (stun >= 0.0F) {
            float dazed = Anim.window(stun, 0.0F, 0.2F) * (1.0F - Anim.window(stun, 2.2F, 2.5F));
            float wobble = Mth.sin(ageInTicks * 0.35F);
            torso.zRot += wobble * 0.18F * dazed;
            torso.xRot += 0.3F * dazed;
            head.zRot += wobble * 0.3F * dazed;
            head.xRot += 0.35F * dazed;
            Anim.blendRotation(leftArm, -0.85F, 0.2F, -0.35F, dazed);
            Anim.blendRotation(leftForearm, -1.5F, 0.0F, 0.0F, dazed);
            rightArm.xRot = Mth.lerp(dazed, rightArm.xRot, 0.1F);
            jaw.xRot += 0.4F * dazed;
            body.y += 2.0F * dazed;
        }
        float punch = Anim.elapsed(entity.punchAnimation, ageInTicks);
        if (punch >= 0.0F) {
            float wind = Anim.window(punch, 0.0F, 0.3F);
            float hit = Anim.window(punch, 0.32F, 0.45F);
            float back = Anim.window(punch, 0.6F, 0.9F);
            Anim.blendRotation(rightArm, -1.0F, 0.4F, 0.5F, wind * (1.0F - hit));
            Anim.blendRotation(rightArm, -1.6F, -0.3F, 0.0F, hit * (1.0F - back));
            Anim.blendX(rightForearm, -0.9F, wind * (1.0F - hit));
            torso.yRot += 0.4F * wind * (1.0F - hit) - 0.45F * hit * (1.0F - back);
        }
        float bash = Anim.elapsed(entity.bashAnimation, ageInTicks);
        if (bash >= 0.0F) {
            float hit = Anim.window(bash, 0.32F, 0.42F);
            float pull = Anim.window(bash, 0.0F, 0.3F) * (1.0F - hit);
            float push = hit * (1.0F - Anim.window(bash, 0.6F, 0.9F));
            leftArm.xRot += 0.3F * pull - 0.3F * push;
            leftArm.z += 1.0F * pull - 3.0F * push;
            torso.yRot += 0.3F * pull - 0.35F * push;
            torso.xRot += 0.2F * push;
        }
        float lift = Anim.elapsed(entity.liftAnimation, ageInTicks);
        if (lift >= 0.0F) {
            float reach = Anim.window(lift, 0.0F, 0.3F);
            float raise = Anim.window(lift, 0.35F, 0.8F);
            float hurl = Anim.window(lift, 1.55F, 1.7F);
            torso.xRot += 0.35F * reach * (1.0F - raise) - 0.15F * raise * (1.0F - hurl) + 0.3F * hurl;
            Anim.blendRotation(rightArm, -1.2F, 0.0F, 0.2F, reach);
            Anim.blendRotation(rightArm, -2.9F, 0.0F, 0.25F, raise);
            Anim.blendRotation(rightArm, -0.6F, 0.2F, 0.0F, hurl);
            Anim.blendX(rightForearm, -0.3F, raise * (1.0F - hurl));
            jaw.xRot += 0.4F * raise;
        }
        float roar = Anim.elapsed(entity.roarAnimation, ageInTicks);
        if (roar >= 0.0F) {
            float up = Anim.window(roar, 0.0F, 0.35F) * (1.0F - Anim.window(roar, 1.4F, 1.7F));
            float tremble = Mth.sin(ageInTicks * 3.3F) * 0.04F * up;
            torso.xRot -= 0.4F * up;
            head.xRot -= 0.55F * up;
            jaw.xRot += 0.8F * up + tremble;
            Anim.blendRotation(rightArm, -0.5F, 0.0F, 1.0F + tremble, up);
            Anim.blendRotation(leftArm, -0.4F, 0.2F, -0.8F - tremble, up);
            Anim.blendRotation(leftForearm, -1.62F, 0.0F, 0.0F, up);
        }
    }

    private void brace(float guard) {
        body.y += 1.5F * guard;
        torso.yRot += 0.28F * guard;
        torso.xRot += 0.08F * guard;
        rightLeg.xRot -= 0.25F * guard;
        rightShin.xRot += 0.3F * guard;
        leftLeg.xRot -= 0.12F * guard;
        leftShin.xRot += 0.3F * guard;
        Anim.blendRotation(leftArm, -1.4F, 0.0F, -0.1F, Math.min(1.0F, guard * 1.6F));
        leftArm.z -= 2.0F * guard;
        Anim.blendRotation(leftForearm, -0.1999F, 0.307F, 1.2593F, guard * guard);
    }
}
