package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Drifter;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class DrifterModel extends HierarchicalModel<Drifter> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("drifter"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart skirt;
    private final ModelPart torso;
    private final ModelPart neck;
    private final ModelPart head;
    private final ModelPart fringe;
    private final ModelPart mane;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;

    public DrifterModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        skirt = hips.getChild("skirt");
        torso = hips.getChild("torso");
        neck = torso.getChild("neck");
        head = neck.getChild("head");
        fringe = head.getChild("fringe");
        mane = head.getChild("mane");
        jaw = head.getChild("jaw");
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
                .texOffs(38, 0).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 14.0F, 3.0F)
                .texOffs(78, 31).addBox(-1.5F, 12.0F, -2.0F, 3.0F, 3.0F, 3.0F), PartPose.offset(-2.5F, -28.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(50, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 13.0F, 2.0F)
                .texOffs(64, 31).addBox(-1.5F, 12.0F, -3.5F, 3.0F, 2.0F, 4.0F)
                .texOffs(12, 40).addBox(-1.5F, 13.0F, -4.5F, 1.0F, 1.0F, 1.0F)
                .texOffs(16, 40).addBox(0.5F, 13.0F, -4.5F, 1.0F, 1.0F, 1.0F), PartPose.offset(0.0F, 14.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(38, 0).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 14.0F, 3.0F)
                .texOffs(78, 31).mirror().addBox(-1.5F, 12.0F, -2.0F, 3.0F, 3.0F, 3.0F), PartPose.offset(2.5F, -28.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(50, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 13.0F, 2.0F)
                .texOffs(64, 31).mirror().addBox(-1.5F, 12.0F, -3.5F, 3.0F, 2.0F, 4.0F)
                .texOffs(12, 40).mirror().addBox(-1.5F, 13.0F, -4.5F, 1.0F, 1.0F, 1.0F)
                .texOffs(16, 40).mirror().addBox(0.5F, 13.0F, -4.5F, 1.0F, 1.0F, 1.0F), PartPose.offset(0.0F, 14.0F, 0.0F));

        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(72, 19).addBox(-4.0F, -3.0F, -2.5F, 8.0F, 4.0F, 5.0F), PartPose.offset(0.0F, -28.0F, 0.0F));
        hips.addOrReplaceChild("skirt", CubeListBuilder.create()
                .texOffs(42, 31).addBox(-4.5F, 0.0F, -3.0F, 9.0F, 7.0F, 0.0F)
                .texOffs(0, 31).addBox(-4.5F, 0.0F, 3.0F, 9.0F, 9.0F, 0.0F)
                .texOffs(66, 0).addBox(-4.5F, 0.0F, -3.0F, 0.0F, 8.0F, 6.0F)
                .texOffs(78, 0).addBox(4.5F, 0.0F, -3.0F, 0.0F, 8.0F, 6.0F), PartPose.offset(0.0F, 0.5F, 0.0F));

        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(98, 19).addBox(-3.0F, -5.0F, -2.0F, 6.0F, 5.0F, 4.0F)
                .texOffs(102, 0).addBox(-4.0F, -12.0F, -2.5F, 8.0F, 7.0F, 5.0F)
                .texOffs(40, 19).addBox(-5.0F, -13.0F, -3.0F, 10.0F, 3.0F, 6.0F)
                .texOffs(20, 19).addBox(-0.5F, -12.0F, 2.5F, 1.0F, 11.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.3F, 0.0F, 0.0F));

        PartDefinition neck = torso.addOrReplaceChild("neck", CubeListBuilder.create()
                .texOffs(90, 31).addBox(-1.0F, -4.0F, -1.0F, 2.0F, 4.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -13.0F, -0.5F, 0.3F, 0.0F, 0.0F));
        PartDefinition head = neck.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 19).addBox(-2.5F, -7.0F, -3.0F, 5.0F, 7.0F, 5.0F)
                .texOffs(18, 31).addBox(-3.0F, -7.5F, -3.5F, 6.0F, 2.0F, 6.0F), PartPose.offsetAndRotation(0.0F, -4.0F, 0.0F, -0.4F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(106, 31).addBox(-2.0F, 0.0F, -3.0F, 4.0F, 2.0F, 3.0F), PartPose.offset(0.0F, -1.0F, 0.5F));
        head.addOrReplaceChild("fringe", CubeListBuilder.create()
                .texOffs(28, 19).addBox(-3.0F, 0.0F, 0.0F, 6.0F, 10.0F, 0.0F)
                .texOffs(98, 0).addBox(-3.5F, 0.0F, 0.6F, 2.0F, 13.0F, 0.0F)
                .texOffs(24, 19).addBox(1.5F, 0.0F, 0.6F, 2.0F, 12.0F, 0.0F), PartPose.offsetAndRotation(0.0F, -6.5F, -3.6F, -0.05F, 0.0F, 0.0F));
        head.addOrReplaceChild("mane", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.5F, 0.0F, 0.0F, 7.0F, 17.0F, 0.0F)
                .texOffs(0, 0).addBox(-3.5F, 0.0F, -6.0F, 0.0F, 13.0F, 6.0F)
                .texOffs(12, 0).addBox(3.5F, 0.0F, -6.0F, 0.0F, 13.0F, 6.0F), PartPose.offsetAndRotation(0.0F, -7.0F, 2.6F, 0.1F, 0.0F, 0.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(58, 0).addBox(-1.5F, -1.0F, -1.0F, 2.0F, 13.0F, 2.0F), PartPose.offsetAndRotation(-5.0F, -12.0F, 0.0F, 0.0F, 0.0F, 0.12F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(90, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 12.0F, 2.0F)
                .texOffs(0, 40).addBox(-1.5F, 11.0F, -1.5F, 3.0F, 2.0F, 3.0F)
                .texOffs(98, 31).addBox(-1.5F, 13.0F, -1.5F, 1.0F, 5.0F, 1.0F)
                .texOffs(60, 31).addBox(0.5F, 13.0F, -1.5F, 1.0F, 6.0F, 1.0F)
                .texOffs(102, 31).addBox(-0.5F, 13.0F, 0.5F, 1.0F, 5.0F, 1.0F), PartPose.offsetAndRotation(-0.5F, 12.0F, 0.0F, -0.2F, 0.0F, 0.0F));
        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(58, 0).mirror().addBox(-0.5F, -1.0F, -1.0F, 2.0F, 13.0F, 2.0F), PartPose.offsetAndRotation(5.0F, -12.0F, 0.0F, 0.0F, 0.0F, -0.12F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(90, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 12.0F, 2.0F)
                .texOffs(0, 40).mirror().addBox(-1.5F, 11.0F, -1.5F, 3.0F, 2.0F, 3.0F)
                .texOffs(98, 31).mirror().addBox(-1.5F, 13.0F, -1.5F, 1.0F, 5.0F, 1.0F)
                .texOffs(60, 31).mirror().addBox(0.5F, 13.0F, -1.5F, 1.0F, 6.0F, 1.0F)
                .texOffs(102, 31).mirror().addBox(-0.5F, 13.0F, 0.5F, 1.0F, 5.0F, 1.0F), PartPose.offsetAndRotation(0.5F, 12.0F, 0.0F, -0.2F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Drifter entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.55F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;

        gait.legs(rightLeg, leftLeg);
        rightShin.xRot = Math.max(0.0F, -swing) * 1.1F * amount + 0.1F;
        leftShin.xRot = Math.max(0.0F, swing) * 1.1F * amount + 0.1F;
        hips.y += gait.bob() * 1.6F;
        torso.zRot = -swing * 0.12F * amount + Mth.sin(ageInTicks * 0.04F + seed) * 0.05F;
        torso.xRot += amount * 0.25F + Mth.sin(ageInTicks * 0.07F + seed) * 0.04F;
        skirt.xRot = -amount * 0.25F + Mth.sin(ageInTicks * 0.1F + seed) * 0.04F;
        skirt.zRot = swing * 0.06F * amount;

        neck.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.4F;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.6F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.6F;
        head.zRot = Mth.sin(ageInTicks * 0.03F + seed) * 0.3F + 0.2F;
        fringe.xRot = -head.xRot * 0.6F + Mth.sin(ageInTicks * 0.08F + seed) * 0.05F + amount * 0.2F;
        mane.xRot = 0.1F + amount * 0.45F + Mth.sin(ageInTicks * 0.09F + seed) * 0.06F;
        mane.zRot = Mth.sin(ageInTicks * 0.06F + seed) * 0.05F;

        rightArm.xRot = -swing * 0.6F * amount + Mth.sin(ageInTicks * 0.05F + seed) * 0.06F;
        leftArm.xRot = swing * 0.6F * amount + Mth.sin(ageInTicks * 0.05F + seed + 2.0F) * 0.06F;
        rightArm.zRot += Mth.sin(ageInTicks * 0.04F + seed) * 0.05F;
        leftArm.zRot -= Mth.sin(ageInTicks * 0.04F + seed + 1.0F) * 0.05F;
        rightForearm.xRot -= 0.2F + Math.max(0.0F, swing) * 0.4F * amount;
        leftForearm.xRot -= 0.2F + Math.max(0.0F, -swing) * 0.4F * amount;

        float dash = entity.blend(Drifter.ACTION_DASH, partial);
        if (dash > 0.0F) {
            float run = Mth.sin(limbSwing * 0.9F);
            Anim.blendX(torso, 1.0F, dash);
            Anim.blendX(neck, -0.2F, dash);
            Anim.blendX(head, -0.9F, dash);
            Anim.blendRotation(rightArm, 1.2F, 0.0F, 0.5F, dash);
            Anim.blendRotation(leftArm, 1.2F, 0.0F, -0.5F, dash);
            Anim.blendX(rightForearm, 0.2F, dash);
            Anim.blendX(leftForearm, 0.2F, dash);
            Anim.blendX(mane, 1.3F, dash);
            Anim.blendX(fringe, 0.6F, dash);
            Anim.blendX(rightLeg, run * 1.2F, dash);
            Anim.blendX(leftLeg, -run * 1.2F, dash);
            Anim.blendX(rightShin, Math.max(0.0F, -run) * 1.6F, dash);
            Anim.blendX(leftShin, Math.max(0.0F, run) * 1.6F, dash);
        }

        float crouch = entity.blend(Drifter.ACTION_CROUCH, partial);
        if (crouch > 0.0F) {
            float depth = entity.getAction() == Drifter.ACTION_CROUCH ? 0.35F + 0.65F * Anim.smooth(entity.actionProgress(partial)) : 1.0F;
            squat(crouch * depth, 1.1F, 2.0F);
            Anim.blendX(torso, 1.1F, crouch);
            Anim.blendRotation(rightArm, 0.7F, 0.0F, 0.8F, crouch);
            Anim.blendRotation(leftArm, 0.7F, 0.0F, -0.8F, crouch);
            Anim.blendX(rightForearm, -0.9F, crouch);
            Anim.blendX(leftForearm, -0.9F, crouch);
            Anim.blendX(head, -0.9F, crouch);
            Anim.blendX(mane, 0.5F, crouch);
        }

        float leap = entity.blend(Drifter.ACTION_LEAP, partial);
        if (leap > 0.0F) {
            if (entity.getAction() == Drifter.ACTION_LEAP || !entity.onGround()) {
                float fall = Mth.clamp(0.5F - entity.lift(partial) * 2.5F, 0.0F, 1.0F);
                Anim.blendX(torso, Mth.lerp(fall, 0.9F, 0.25F), leap);
                Anim.blendX(head, Mth.lerp(fall, -0.9F, -0.3F), leap);
                Anim.blendRotation(rightArm, Mth.lerp(fall, -2.7F, -1.5F), 0.0F, Mth.lerp(fall, 0.25F, 1.0F), leap);
                Anim.blendRotation(leftArm, Mth.lerp(fall, -2.7F, -1.5F), 0.0F, -Mth.lerp(fall, 0.25F, 1.0F), leap);
                Anim.blendX(rightForearm, Mth.lerp(fall, -0.2F, -1.1F), leap);
                Anim.blendX(leftForearm, Mth.lerp(fall, -0.2F, -1.1F), leap);
                Anim.blendX(rightLeg, Mth.lerp(fall, 0.8F, -1.0F), leap);
                Anim.blendX(leftLeg, Mth.lerp(fall, 0.45F, -0.7F), leap);
                Anim.blendX(rightShin, Mth.lerp(fall, 0.5F, 1.3F), leap);
                Anim.blendX(leftShin, Mth.lerp(fall, 0.9F, 1.0F), leap);
                Anim.blendX(mane, Mth.lerp(fall, 1.2F, -0.4F), leap);
                Anim.blendX(fringe, Mth.lerp(fall, 0.7F, -0.2F), leap);
                Anim.blendX(skirt, Mth.lerp(fall, 0.6F, -0.5F), leap);
            } else {
                squat(leap * 0.6F, 0.9F, 1.6F);
                Anim.blendX(torso, 0.8F, leap);
                Anim.blendRotation(rightArm, 0.3F, 0.0F, 0.7F, leap);
                Anim.blendRotation(leftArm, 0.3F, 0.0F, -0.7F, leap);
            }
        }

        float cling = entity.blend(Drifter.ACTION_CLING, partial);
        if (cling > 0.0F) {
            float sway = Mth.sin(ageInTicks * 0.5F) * 0.04F;
            root.z += 3.0F * cling;
            Anim.blendX(torso, 0.75F + sway, cling);
            Anim.blendX(neck, -0.2F, cling);
            Anim.blendX(head, -0.8F, cling);
            jaw.xRot += 0.35F * cling;
            Anim.blendRotation(rightArm, 0.9F, 0.0F, 1.9F, cling);
            Anim.blendRotation(leftArm, 0.9F, 0.0F, -1.9F, cling);
            Anim.blendX(rightForearm, -0.5F, cling);
            Anim.blendX(leftForearm, -0.5F, cling);
            Anim.blendRotation(rightLeg, -1.25F, 0.55F, 0.0F, cling);
            Anim.blendRotation(leftLeg, -1.05F, -0.55F, 0.0F, cling);
            Anim.blendX(rightShin, 2.4F, cling);
            Anim.blendX(leftShin, 2.2F, cling);
            Anim.blendX(mane, 0.15F, cling);
            Anim.blendX(fringe, 0.5F, cling);
            Anim.blendX(skirt, -0.6F, cling);
        }

        float scream = entity.blend(Drifter.ACTION_SCREAM, partial);
        if (scream > 0.0F) {
            float t = entity.getAction() == Drifter.ACTION_SCREAM ? entity.actionProgress(partial) : 1.0F;
            float s = Mth.sin(Math.min(1.0F, t * 1.4F) * Mth.PI * 0.5F) * scream;
            float shake = Mth.sin(ageInTicks * 2.6F) * s;
            Anim.blendX(torso, -0.6F, s);
            Anim.blendX(neck, -0.3F, s);
            Anim.blendX(head, -1.1F, s);
            head.zRot = Mth.lerp(s, head.zRot, shake * 0.12F);
            jaw.xRot += 1.1F * s;
            Anim.blendRotation(rightArm, -0.5F, 0.0F, 1.6F, s);
            Anim.blendRotation(leftArm, -0.5F, 0.0F, -1.6F, s);
            Anim.blendX(rightForearm, -0.8F, s);
            Anim.blendX(leftForearm, -0.8F, s);
            Anim.blendX(fringe, 0.9F, s);
            Anim.blendX(mane, 0.8F + shake * 0.1F, s);
            squat(0.25F * s, 0.5F, 0.9F);
        }

        float flurry = entity.blend(Drifter.ACTION_FLURRY, partial);
        if (flurry > 0.0F) {
            float t = entity.getAction() == Drifter.ACTION_FLURRY ? entity.actionProgress(partial) : 1.0F;
            float grab = 1.0F - Anim.window(t, 0.12F, 0.22F);
            float claw = (1.0F - grab) * flurry;
            float beat = Mth.sin(ageInTicks * Mth.TWO_PI / 6.0F);
            Anim.blendX(torso, 0.75F, flurry);
            Anim.blendX(neck, 0.0F, flurry);
            Anim.blendX(head, -0.75F, flurry);
            jaw.xRot += 0.7F * flurry;
            Anim.blendRotation(rightArm, -1.5F, 0.0F, 0.75F, grab * flurry);
            Anim.blendRotation(leftArm, -1.5F, 0.0F, -0.75F, grab * flurry);
            Anim.blendRotation(rightArm, -1.75F + beat * 0.85F, 0.0F, -0.15F, claw);
            Anim.blendRotation(leftArm, -1.75F - beat * 0.85F, 0.0F, 0.15F, claw);
            Anim.blendX(rightForearm, -0.55F - beat * 0.35F, flurry);
            Anim.blendX(leftForearm, -0.55F + beat * 0.35F, flurry);
            torso.yRot += beat * 0.22F * claw;
            torso.zRot += beat * 0.06F * claw;
            Anim.blendX(mane, 0.7F + beat * 0.1F, flurry);
            Anim.blendX(fringe, 0.5F, flurry);
            squat(0.3F * flurry, 0.5F, 0.9F);
        }

        float strike = entity.strike(partial);
        if (strike >= 0.0F) {
            boolean right = entity.strikeRight();
            float side = right ? 1.0F : -1.0F;
            ModelPart arm = right ? rightArm : leftArm;
            ModelPart fore = right ? rightForearm : leftForearm;
            ModelPart other = right ? leftArm : rightArm;
            float raise = Anim.window(strike, 0.0F, 0.14F);
            float slash = Anim.window(strike, 0.14F, 0.36F);
            float settle = Anim.window(strike, 0.5F, 1.0F);
            float up = raise * (1.0F - slash);
            float through = slash * (1.0F - settle);
            Anim.blendRotation(arm, -2.5F, 0.0F, side * 0.5F, up);
            Anim.blendRotation(arm, -0.5F, 0.0F, -side * 0.55F, through);
            Anim.blendX(fore, -0.9F, up);
            Anim.blendX(fore, -0.3F, through);
            Anim.blendRotation(other, 0.6F, 0.0F, -side * 0.35F, through);
            torso.yRot += side * (-0.3F * up + 0.5F * through);
            torso.xRot += 0.25F * through;
            head.xRot -= 0.2F * through;
            jaw.xRot += 0.5F * (up + through);
        }
    }

    private void squat(float amount, float thigh, float shin) {
        if (amount <= 0.0F) {
            return;
        }
        float drop = 14.0F * (1.0F - Mth.cos(thigh * amount)) + 13.0F * (1.0F - Mth.cos((shin - thigh) * amount));
        hips.y += drop;
        rightLeg.y += drop;
        leftLeg.y += drop;
        Anim.blendX(rightLeg, -thigh, amount);
        Anim.blendX(leftLeg, -thigh, amount);
        Anim.blendX(rightShin, shin, amount);
        Anim.blendX(leftShin, shin, amount);
    }
}
