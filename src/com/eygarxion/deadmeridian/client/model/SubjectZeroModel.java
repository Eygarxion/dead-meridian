package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.SubjectZero;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class SubjectZeroModel extends HierarchicalModel<SubjectZero> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("subject_zero"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart gown;
    private final ModelPart head;
    private final ModelPart brain;
    private final ModelPart tube;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;

    public SubjectZeroModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        gown = body.getChild("gown");
        head = body.getChild("head");
        brain = head.getChild("brain");
        rightArm = body.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = body.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        tube = leftForearm.getChild("tube");
        rightLeg = root.getChild("right_leg");
        rightShin = rightLeg.getChild("right_shin");
        leftLeg = root.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));
        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(42, 0).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 8.0F, 3.0F), PartPose.offset(-2.0F, -15.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(102, 0).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 7.0F, 3.0F)
                .texOffs(0, 31).addBox(-1.5F, 6.0F, -3.5F, 3.0F, 1.0F, 2.0F)
                .texOffs(22, 24).addBox(-2.0F, 3.0F, -2.0F, 4.0F, 2.0F, 4.0F)
                .texOffs(116, 24).addBox(2.0F, 4.0F, -0.5F, 1.0F, 3.0F, 1.0F), PartPose.offset(0.0F, 8.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(42, 0).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 8.0F, 3.0F), PartPose.offset(2.0F, -15.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(102, 0).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 7.0F, 3.0F)
                .texOffs(0, 31).mirror().addBox(-1.5F, 6.0F, -3.5F, 3.0F, 1.0F, 2.0F), PartPose.offset(0.0F, 8.0F, 0.0F));
        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(70, 14).addBox(-3.5F, -3.0F, -2.0F, 7.0F, 3.0F, 4.0F)
                .texOffs(0, 24).addBox(-3.0F, -7.0F, -1.5F, 6.0F, 4.0F, 3.0F)
                .texOffs(78, 0).addBox(-4.0F, -13.0F, -2.0F, 8.0F, 6.0F, 4.0F)
                .texOffs(10, 31).addBox(-1.0F, -14.0F, -1.0F, 2.0F, 1.0F, 2.0F)
                .texOffs(74, 24).addBox(-2.0F, -14.5F, -2.0F, 4.0F, 1.0F, 4.0F)
                .texOffs(46, 31).addBox(-1.0F, -12.0F, 2.0F, 2.0F, 1.0F, 1.0F)
                .texOffs(52, 31).addBox(-1.0F, -9.5F, 2.0F, 2.0F, 1.0F, 1.0F)
                .texOffs(58, 31).addBox(-1.0F, -6.0F, 1.5F, 2.0F, 1.0F, 1.0F)
                .texOffs(94, 24).addBox(-5.5F, -13.5F, -1.5F, 2.0F, 1.0F, 3.0F), PartPose.offset(0.0F, -15.0F, 0.0F));
        body.addOrReplaceChild("gown", CubeListBuilder.create()
                .texOffs(52, 14).addBox(-4.5F, 0.0F, -2.5F, 9.0F, 8.0F, 0.0F)
                .texOffs(0, 14).addBox(-4.5F, 0.0F, 2.5F, 4.0F, 10.0F, 0.0F)
                .texOffs(66, 24).addBox(0.5F, 0.0F, 2.5F, 4.0F, 6.0F, 0.0F)
                .texOffs(32, 0).addBox(-4.5F, 0.0F, -2.5F, 0.0F, 7.0F, 5.0F)
                .texOffs(114, 0).addBox(4.5F, 0.0F, -2.5F, 0.0F, 5.0F, 5.0F), PartPose.offset(0.0F, -3.0F, 0.0F));
        PartDefinition head = body.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-3.5F, -7.0F, -3.5F, 7.0F, 7.0F, 7.0F)
                .texOffs(8, 14).addBox(-4.0F, -7.5F, -4.0F, 8.0F, 1.0F, 8.0F)
                .texOffs(104, 24).addBox(-4.5F, -8.0F, -1.0F, 1.0F, 2.0F, 2.0F)
                .texOffs(110, 24).addBox(3.5F, -8.0F, -1.0F, 1.0F, 2.0F, 2.0F)
                .texOffs(18, 24).addBox(2.0F, -7.0F, 3.5F, 1.0F, 6.0F, 1.0F)
                .texOffs(64, 31).addBox(-3.0F, -3.0F, -4.0F, 2.0F, 1.0F, 1.0F), PartPose.offset(0.0F, -14.0F, 0.0F));
        head.addOrReplaceChild("brain", CubeListBuilder.create()
                .texOffs(92, 14).addBox(-2.5F, -2.0F, -2.5F, 5.0F, 2.0F, 5.0F)
                .texOffs(54, 24).addBox(-3.0F, -2.5F, 0.5F, 3.0F, 3.0F, 3.0F)
                .texOffs(18, 31).addBox(1.0F, -3.0F, -2.0F, 2.0F, 1.0F, 2.0F), PartPose.offset(0.0F, -7.0F, 0.0F));
        PartDefinition rightArm = body.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(54, 0).addBox(-2.5F, -1.0F, -1.5F, 3.0F, 8.0F, 3.0F), PartPose.offset(-5.0F, -12.0F, 0.0F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(66, 0).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 8.0F, 3.0F)
                .texOffs(26, 31).addBox(-1.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(30, 31).addBox(-0.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(34, 31).addBox(0.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(40, 14).addBox(-2.5F, 1.0F, -2.0F, 2.0F, 5.0F, 4.0F)
                .texOffs(38, 31).addBox(-1.5F, 10.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(42, 31).addBox(0.5F, 10.0F, -1.5F, 1.0F, 2.0F, 1.0F), PartPose.offset(-1.0F, 7.0F, 0.0F));
        PartDefinition leftArm = body.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(54, 0).mirror().addBox(-0.5F, -1.0F, -1.5F, 3.0F, 8.0F, 3.0F), PartPose.offset(5.0F, -12.0F, 0.0F));
        PartDefinition leftForearm = leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(66, 0).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 8.0F, 3.0F)
                .texOffs(26, 31).mirror().addBox(-1.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(30, 31).mirror().addBox(-0.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(34, 31).mirror().addBox(0.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(38, 24).addBox(-2.0F, 4.0F, -2.0F, 4.0F, 2.0F, 4.0F)
                .texOffs(90, 24).addBox(-2.5F, 5.0F, 0.0F, 1.0F, 4.0F, 1.0F), PartPose.offset(1.0F, 7.0F, 0.0F));
        leftForearm.addOrReplaceChild("tube", CubeListBuilder.create()
                .texOffs(28, 0).addBox(-0.5F, 0.0F, -0.5F, 1.0F, 12.0F, 1.0F), PartPose.offsetAndRotation(0.5F, 2.0F, -2.2F, 0.15F, 0.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(SubjectZero entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.5F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;
        float breath = Mth.sin(ageInTicks * 0.04F + seed);
        float twitch = Math.max(0.0F, Mth.sin(ageInTicks * 0.045F + seed) - 0.92F) * 12.5F;

        gait.legs(rightLeg, leftLeg);
        rightShin.xRot = Math.max(0.0F, -swing) * 0.9F * amount;
        leftShin.xRot = Math.max(0.0F, swing) * 0.9F * amount;
        body.y += gait.bob() * 0.6F;
        body.xRot = 0.05F + amount * 0.06F + breath * 0.01F;
        body.zRot = 0.04F;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD;
        head.xRot = headPitch * Mth.DEG_TO_RAD + breath * 0.02F;
        head.zRot = 0.32F + breath * 0.04F - twitch * 0.5F;
        head.yRot += twitch * 0.25F;
        rightArm.xRot = -swing * 0.18F * amount + breath * 0.02F;
        leftArm.xRot = swing * 0.18F * amount - breath * 0.02F;
        rightArm.zRot = 0.07F;
        leftArm.zRot = -0.07F;
        rightForearm.xRot = -0.12F - twitch * 0.4F;
        leftForearm.xRot = -0.05F;
        tube.xRot = 0.15F - leftForearm.xRot - leftArm.xRot + Mth.sin(ageInTicks * 0.1F + seed) * 0.08F;
        gown.xRot = -amount * 0.15F + Mth.sin(ageInTicks * 0.08F + seed) * 0.03F;
        float throb = 1.0F + Mth.sin(ageInTicks * 0.16F + seed) * 0.05F;
        brain.xScale = throb;
        brain.zScale = throb;

        float pulse = entity.blend(SubjectZero.ACTION_PULSE, partial);
        if (pulse > 0.0F) {
            float t = entity.getAction() == SubjectZero.ACTION_PULSE ? entity.actionProgress(partial) : 1.0F;
            float charge = (t < 0.5F ? Anim.smooth(t * 2.0F) : 1.0F - Anim.smooth((t - 0.5F) * 2.0F) * 0.6F) * pulse;
            float tremble = Mth.sin(ageInTicks * 3.0F) * 0.04F * charge;
            Anim.blendRotation(head, -0.5F, 0.0F, tremble, charge);
            Anim.blendRotation(rightArm, 0.0F, 0.0F, 1.2F, charge);
            Anim.blendRotation(leftArm, 0.0F, 0.0F, -1.2F, charge);
            Anim.blendX(rightForearm, -1.0F, charge);
            Anim.blendX(leftForearm, -1.0F, charge);
            Anim.blendX(body, -0.15F, charge);
            brain.yScale = 1.0F + 0.4F * charge;
            body.y -= 1.0F * charge;
        }

        float blink = entity.blend(SubjectZero.ACTION_BLINK, partial);
        if (blink > 0.0F) {
            float t = entity.getAction() == SubjectZero.ACTION_BLINK ? entity.actionProgress(partial) : 1.0F;
            float b = Mth.sin(t * Mth.PI) * blink;
            Anim.blendX(body, 0.5F, b);
            Anim.blendX(head, 0.4F, b);
            Anim.blendX(rightArm, 0.6F, b);
            Anim.blendX(leftArm, 0.6F, b);
            root.xScale = 1.0F - 0.5F * b;
            root.zScale = 1.0F - 0.5F * b;
            root.yScale = 1.0F + 0.12F * b;
        }

        float laugh = entity.blend(SubjectZero.ACTION_LAUGH, partial);
        if (laugh > 0.0F) {
            float t = entity.getAction() == SubjectZero.ACTION_LAUGH ? entity.actionProgress(partial) : 1.0F;
            float l = Mth.sin(Math.min(1.0F, t * 2.0F) * Mth.PI * 0.5F) * laugh;
            float shake = Mth.sin(ageInTicks * 1.6F) * l;
            Anim.blendX(body, -0.2F + shake * 0.05F, l);
            Anim.blendRotation(head, -0.7F + shake * 0.1F, 0.0F, shake * 0.15F, l);
            Anim.blendRotation(rightArm, -2.5F, 0.0F, 0.6F, l);
            Anim.blendRotation(leftArm, -1.1F, 0.0F, -1.0F, l);
            Anim.blendX(rightForearm, -0.5F - shake * 0.1F, l);
            Anim.blendX(leftForearm, -0.9F, l);
        }

        float strike = entity.strike(partial);
        if (strike >= 0.0F) {
            float raise = Anim.window(strike, 0.0F, 0.18F);
            float slash = Anim.window(strike, 0.18F, 0.4F);
            float settle = Anim.window(strike, 0.55F, 1.0F);
            float up = raise * (1.0F - slash);
            float through = slash * (1.0F - settle);
            Anim.blendRotation(rightArm, -2.3F, 0.0F, 0.35F, up);
            Anim.blendRotation(rightArm, -0.6F, 0.0F, -0.4F, through);
            Anim.blendX(rightForearm, -0.8F, up);
            Anim.blendX(rightForearm, -0.2F, through);
            body.yRot += -0.2F * up + 0.4F * through;
        }
    }
}
