package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Runaway;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class RunawayModel extends HierarchicalModel<Runaway> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("runaway"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart torso;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightHand;
    private final ModelPart leftHand;
    private final ModelPart rightFoot;
    private final ModelPart leftFoot;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;

    public RunawayModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        torso = hips.getChild("torso");
        head = torso.getChild("head");
        jaw = head.getChild("jaw");
        rightArm = torso.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = torso.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = root.getChild("right_leg");
        rightShin = rightLeg.getChild("right_shin");
        leftLeg = root.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
        rightHand = rightForearm.getChild("right_hand");
        leftHand = leftForearm.getChild("left_hand");
        rightFoot = rightShin.getChild("right_foot");
        leftFoot = leftShin.getChild("left_foot");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));
        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(16, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                .texOffs(32, 33).addBox(-2.5F, 0.5F, -3.0F, 5.0F, 5.0F, 1.0F), PartPose.offsetAndRotation(-3.0F, -20.0F, 0.0F, -0.45F, 0.0F, 0.0F));
        PartDefinition rightShin = rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(92, 0).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 10.0F, 3.0F)
                .texOffs(44, 33).addBox(-1.5F, 1.0F, 1.5F, 3.0F, 5.0F, 1.0F), PartPose.offsetAndRotation(0.0F, 10.0F, 0.0F, 0.95F, 0.0F, 0.0F));
        rightShin.addOrReplaceChild("right_foot", CubeListBuilder.create()
                .texOffs(96, 15).addBox(-2.0F, 0.0F, -4.5F, 4.0F, 2.0F, 6.0F)
                .texOffs(36, 39).addBox(-2.0F, 1.0F, -6.5F, 1.0F, 1.0F, 2.0F)
                .texOffs(42, 39).addBox(1.0F, 1.0F, -6.5F, 1.0F, 1.0F, 2.0F), PartPose.offsetAndRotation(0.0F, 10.0F, 0.0F, -0.5F, 0.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(16, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 10.0F, 4.0F)
                .texOffs(32, 33).mirror().addBox(-2.5F, 0.5F, -3.0F, 5.0F, 5.0F, 1.0F), PartPose.offsetAndRotation(3.0F, -20.0F, 0.0F, -0.45F, 0.0F, 0.0F));
        PartDefinition leftShin = leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(92, 0).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 10.0F, 3.0F)
                .texOffs(44, 33).mirror().addBox(-1.5F, 1.0F, 1.5F, 3.0F, 5.0F, 1.0F)
                .texOffs(0, 33).addBox(-2.0F, 6.5F, -2.0F, 4.0F, 2.0F, 4.0F), PartPose.offsetAndRotation(0.0F, 10.0F, 0.0F, 0.95F, 0.0F, 0.0F));
        leftShin.addOrReplaceChild("left_foot", CubeListBuilder.create()
                .texOffs(96, 15).mirror().addBox(-2.0F, 0.0F, -4.5F, 4.0F, 2.0F, 6.0F)
                .texOffs(36, 39).mirror().addBox(-2.0F, 1.0F, -6.5F, 1.0F, 1.0F, 2.0F)
                .texOffs(42, 39).mirror().addBox(1.0F, 1.0F, -6.5F, 1.0F, 1.0F, 2.0F), PartPose.offsetAndRotation(0.0F, 10.0F, 0.0F, -0.5F, 0.0F, 0.0F));
        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(22, 15).addBox(-4.0F, -3.0F, -2.5F, 8.0F, 4.0F, 5.0F)
                .texOffs(16, 25).addBox(-4.5F, -3.5F, -3.0F, 9.0F, 1.0F, 6.0F), PartPose.offset(0.0F, -20.0F, 0.0F));
        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(0, 15).addBox(-3.5F, -6.0F, -2.0F, 7.0F, 6.0F, 4.0F)
                .texOffs(32, 0).addBox(-5.0F, -13.0F, -3.5F, 10.0F, 7.0F, 6.0F)
                .texOffs(74, 15).addBox(-4.0F, -13.5F, 2.5F, 8.0F, 5.0F, 3.0F)
                .texOffs(86, 25).addBox(-2.0F, -15.0F, -3.5F, 4.0F, 3.0F, 4.0F)
                .texOffs(104, 33).addBox(-1.0F, -15.5F, 4.5F, 2.0F, 3.0F, 2.0F)
                .texOffs(74, 33).addBox(-1.0F, -11.0F, 5.5F, 2.0F, 2.0F, 3.0F)
                .texOffs(84, 33).addBox(-1.0F, -7.5F, 2.0F, 2.0F, 2.0F, 3.0F)
                .texOffs(8, 39).addBox(-0.5F, -4.0F, 2.0F, 1.0F, 2.0F, 2.0F)
                .texOffs(60, 33).addBox(-1.0F, -12.5F, -4.5F, 6.0F, 4.0F, 1.0F)
                .texOffs(48, 15).addBox(3.0F, -14.0F, -4.5F, 2.0F, 1.0F, 8.0F)
                .texOffs(14, 39).addBox(-3.0F, -9.5F, 5.5F, 1.0F, 2.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.7F, 0.0F, 0.0F));
        PartDefinition head = torso.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(64, 0).addBox(-3.5F, -6.0F, -5.0F, 7.0F, 6.0F, 7.0F)
                .texOffs(20, 39).addBox(-3.5F, -5.0F, -6.0F, 7.0F, 2.0F, 1.0F)
                .texOffs(102, 25).addBox(-1.0F, -7.0F, -4.0F, 2.0F, 1.0F, 6.0F)
                .texOffs(0, 39).addBox(-4.5F, -6.5F, -1.5F, 2.0F, 2.0F, 2.0F), PartPose.offsetAndRotation(0.0F, -14.0F, -2.5F, -0.6F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(46, 25).addBox(-3.0F, 0.0F, -4.5F, 6.0F, 2.0F, 5.0F)
                .texOffs(66, 39).addBox(-3.0F, -1.0F, -4.5F, 1.0F, 1.0F, 1.0F)
                .texOffs(70, 39).addBox(2.0F, -1.0F, -4.5F, 1.0F, 1.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -1.0F, -0.5F, 0.18F, 0.0F, 0.0F));
        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(0, 25).addBox(-2.5F, -2.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                .texOffs(104, 0).addBox(-1.5F, 2.0F, -1.5F, 3.0F, 9.0F, 3.0F)
                .texOffs(112, 33).addBox(-3.5F, -4.5F, -1.0F, 2.0F, 3.0F, 2.0F), PartPose.offsetAndRotation(-6.5F, -11.5F, -0.5F, -0.35F, 0.0F, 0.15F));
        PartDefinition rightForearm = rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 11.0F, 4.0F)
                .texOffs(68, 15).addBox(-0.5F, 1.0F, 2.0F, 1.0F, 7.0F, 2.0F)
                .texOffs(94, 33).addBox(-1.0F, -1.5F, 1.5F, 2.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(0.0F, 11.0F, 0.0F, -0.5F, 0.0F, 0.0F));
        rightForearm.addOrReplaceChild("right_hand", CubeListBuilder.create()
                .texOffs(68, 25).addBox(-2.5F, 0.0F, -2.0F, 5.0F, 3.0F, 4.0F)
                .texOffs(52, 33).addBox(-2.5F, 3.0F, -2.0F, 1.0F, 5.0F, 1.0F)
                .texOffs(118, 25).addBox(-0.5F, 3.0F, -2.0F, 1.0F, 6.0F, 1.0F)
                .texOffs(56, 33).addBox(1.5F, 3.0F, -2.0F, 1.0F, 5.0F, 1.0F)
                .texOffs(48, 39).addBox(-2.5F, 7.0F, -4.0F, 1.0F, 1.0F, 2.0F)
                .texOffs(54, 39).addBox(-0.5F, 8.0F, -4.0F, 1.0F, 1.0F, 2.0F)
                .texOffs(60, 39).addBox(1.5F, 7.0F, -4.0F, 1.0F, 1.0F, 2.0F)
                .texOffs(120, 33).addBox(1.5F, 2.0F, 1.0F, 1.0F, 4.0F, 1.0F), PartPose.offset(0.0F, 11.0F, 0.0F));
        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(0, 25).mirror().addBox(-1.5F, -2.0F, -2.0F, 4.0F, 4.0F, 4.0F)
                .texOffs(104, 0).mirror().addBox(-1.5F, 2.0F, -1.5F, 3.0F, 9.0F, 3.0F)
                .texOffs(16, 33).addBox(-2.0F, 5.0F, -2.0F, 4.0F, 2.0F, 4.0F), PartPose.offsetAndRotation(6.5F, -11.5F, -0.5F, -0.35F, 0.0F, -0.15F));
        PartDefinition leftForearm = leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(0, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 11.0F, 4.0F)
                .texOffs(68, 15).mirror().addBox(-0.5F, 1.0F, 2.0F, 1.0F, 7.0F, 2.0F)
                .texOffs(94, 33).mirror().addBox(-1.0F, -1.5F, 1.5F, 2.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(0.0F, 11.0F, 0.0F, -0.5F, 0.0F, 0.0F));
        leftForearm.addOrReplaceChild("left_hand", CubeListBuilder.create()
                .texOffs(68, 25).mirror().addBox(-2.5F, 0.0F, -2.0F, 5.0F, 3.0F, 4.0F)
                .texOffs(52, 33).mirror().addBox(-2.5F, 3.0F, -2.0F, 1.0F, 5.0F, 1.0F)
                .texOffs(118, 25).mirror().addBox(-0.5F, 3.0F, -2.0F, 1.0F, 6.0F, 1.0F)
                .texOffs(56, 33).mirror().addBox(1.5F, 3.0F, -2.0F, 1.0F, 5.0F, 1.0F)
                .texOffs(48, 39).mirror().addBox(-2.5F, 7.0F, -4.0F, 1.0F, 1.0F, 2.0F)
                .texOffs(54, 39).mirror().addBox(-0.5F, 8.0F, -4.0F, 1.0F, 1.0F, 2.0F)
                .texOffs(60, 39).mirror().addBox(1.5F, 7.0F, -4.0F, 1.0F, 1.0F, 2.0F)
                .texOffs(120, 33).mirror().addBox(-2.5F, 2.0F, 1.0F, 1.0F, 4.0F, 1.0F), PartPose.offset(0.0F, 11.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Runaway entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.6F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;
        float breath = Mth.sin(ageInTicks * 0.09F + seed);

        gait.legs(rightLeg, leftLeg);
        float rightKnee = Math.max(0.0F, -swing) * 0.9F * amount;
        float leftKnee = Math.max(0.0F, swing) * 0.9F * amount;
        rightShin.xRot += rightKnee;
        leftShin.xRot += leftKnee;
        rightFoot.xRot -= rightKnee * 0.6F;
        leftFoot.xRot -= leftKnee * 0.6F;
        hips.y += gait.bob() * 1.2F;
        torso.xRot += amount * 0.3F + breath * 0.03F;
        torso.zRot = -swing * 0.1F * amount;
        torso.yRot = swing * 0.12F * amount;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.8F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.6F - amount * 0.3F;
        head.zRot = Mth.sin(ageInTicks * 0.05F + seed) * 0.1F;
        jaw.xRot += Mth.sin(ageInTicks * 0.15F + seed) * 0.07F + 0.06F;
        rightArm.xRot += swing * 0.95F * amount + breath * 0.04F;
        leftArm.xRot -= swing * 0.95F * amount - breath * 0.04F;
        rightForearm.xRot -= Math.max(0.0F, swing) * 0.5F * amount;
        leftForearm.xRot -= Math.max(0.0F, -swing) * 0.5F * amount;
        float flex = Mth.sin(ageInTicks * 0.2F + seed) * 0.12F;
        rightHand.xRot = flex - 0.1F;
        leftHand.xRot = -flex - 0.1F;

        float climb = entity.climb(partial);
        if (climb > 0.0F) {
            float c = Mth.sin(ageInTicks * 0.55F);
            Anim.blendX(torso, -0.1F, climb);
            Anim.blendX(head, -0.45F, climb);
            Anim.blendRotation(rightArm, -2.5F + c * 0.55F, 0.0F, 0.25F, climb);
            Anim.blendRotation(leftArm, -2.5F - c * 0.55F, 0.0F, -0.25F, climb);
            Anim.blendX(rightForearm, -0.55F - c * 0.3F, climb);
            Anim.blendX(leftForearm, -0.55F + c * 0.3F, climb);
            Anim.blendX(rightHand, 0.5F, climb);
            Anim.blendX(leftHand, 0.5F, climb);
            Anim.blendX(rightLeg, -1.0F - c * 0.5F, climb);
            Anim.blendX(leftLeg, -1.0F + c * 0.5F, climb);
            Anim.blendX(rightShin, 1.6F, climb);
            Anim.blendX(leftShin, 1.6F, climb);
            Anim.blendX(rightFoot, 0.3F, climb);
            Anim.blendX(leftFoot, 0.3F, climb);
            root.z -= 3.0F * climb;
        }

        float crouch = entity.blend(Runaway.ACTION_CROUCH, partial);
        if (crouch > 0.0F) {
            float depth = entity.getAction() == Runaway.ACTION_CROUCH ? 0.3F + 0.7F * Anim.smooth(entity.actionProgress(partial)) : 1.0F;
            squat(crouch * depth);
            Anim.blendX(torso, 1.15F, crouch);
            Anim.blendX(head, -1.05F, crouch);
            jaw.xRot += 0.4F * crouch;
            Anim.blendRotation(rightArm, 0.55F, 0.0F, 0.6F, crouch);
            Anim.blendRotation(leftArm, 0.55F, 0.0F, -0.6F, crouch);
            Anim.blendX(rightForearm, -1.2F, crouch);
            Anim.blendX(leftForearm, -1.2F, crouch);
            Anim.blendX(rightHand, -0.4F, crouch);
            Anim.blendX(leftHand, -0.4F, crouch);
        }

        float leap = entity.blend(Runaway.ACTION_LEAP, partial);
        if (leap > 0.0F) {
            if (entity.getAction() == Runaway.ACTION_LEAP || !entity.onGround()) {
                float fall = Mth.clamp(0.5F - entity.lift(partial) * 2.0F, 0.0F, 1.0F);
                Anim.blendX(torso, Mth.lerp(fall, 1.05F, 0.6F), leap);
                Anim.blendX(head, Mth.lerp(fall, -1.15F, -0.7F), leap);
                jaw.xRot += 0.7F * leap;
                Anim.blendRotation(rightArm, Mth.lerp(fall, -2.5F, -1.9F), 0.0F, Mth.lerp(fall, 0.3F, 0.75F), leap);
                Anim.blendRotation(leftArm, Mth.lerp(fall, -2.5F, -1.9F), 0.0F, -Mth.lerp(fall, 0.3F, 0.75F), leap);
                Anim.blendX(rightForearm, Mth.lerp(fall, -0.15F, -0.95F), leap);
                Anim.blendX(leftForearm, Mth.lerp(fall, -0.15F, -0.95F), leap);
                Anim.blendX(rightHand, Mth.lerp(fall, -0.3F, 0.5F), leap);
                Anim.blendX(leftHand, Mth.lerp(fall, -0.3F, 0.5F), leap);
                Anim.blendX(rightLeg, Mth.lerp(fall, 0.95F, -1.0F), leap);
                Anim.blendX(leftLeg, Mth.lerp(fall, 0.6F, -0.8F), leap);
                Anim.blendX(rightShin, Mth.lerp(fall, 0.45F, 1.3F), leap);
                Anim.blendX(leftShin, Mth.lerp(fall, 0.8F, 1.1F), leap);
                Anim.blendX(rightFoot, Mth.lerp(fall, 0.5F, -0.3F), leap);
                Anim.blendX(leftFoot, Mth.lerp(fall, 0.5F, -0.3F), leap);
            } else {
                squat(leap * 0.75F);
                Anim.blendX(torso, 1.0F, leap);
                Anim.blendRotation(rightArm, 0.2F, 0.0F, 0.5F, leap);
                Anim.blendRotation(leftArm, 0.2F, 0.0F, -0.5F, leap);
            }
        }

        float pin = entity.blend(Runaway.ACTION_PIN, partial);
        if (pin > 0.0F) {
            float beat = Mth.sin(ageInTicks * Mth.TWO_PI / 16.0F);
            squat(pin * 0.8F);
            Anim.blendX(torso, 1.2F, pin);
            Anim.blendX(head, -0.85F, pin);
            jaw.xRot += (0.5F + Math.abs(beat) * 0.3F) * pin;
            Anim.blendRotation(rightArm, -1.5F + beat * 1.0F, 0.0F, -0.1F, pin);
            Anim.blendRotation(leftArm, -1.5F - beat * 1.0F, 0.0F, 0.1F, pin);
            Anim.blendX(rightForearm, -0.6F - beat * 0.3F, pin);
            Anim.blendX(leftForearm, -0.6F + beat * 0.3F, pin);
            torso.yRot += beat * 0.2F * pin;
        }

        float screech = entity.blend(Runaway.ACTION_SCREECH, partial);
        if (screech > 0.0F) {
            float t = entity.getAction() == Runaway.ACTION_SCREECH ? entity.actionProgress(partial) : 1.0F;
            float s = Mth.sin(Math.min(1.0F, t * 1.5F) * Mth.PI * 0.5F) * screech;
            float shake = Mth.sin(ageInTicks * 2.8F) * s;
            float call = Anim.window(t, 0.25F, 0.4F) * (1.0F - Anim.window(t, 0.6F, 0.85F)) * screech;
            Anim.blendX(torso, -0.15F, s);
            Anim.blendX(head, -1.1F, s);
            head.zRot = Mth.lerp(s, head.zRot, shake * 0.15F);
            jaw.xRot += 1.1F * s;
            Anim.blendRotation(rightArm, -0.6F, 0.0F, 1.5F, s);
            Anim.blendRotation(leftArm, -0.6F, 0.0F, -1.5F, s);
            Anim.blendRotation(rightArm, -2.6F, 0.0F, 0.5F, call);
            Anim.blendX(rightForearm, -0.9F, s);
            Anim.blendX(leftForearm, -0.9F, s);
            Anim.blendX(rightHand, -0.5F, s);
            Anim.blendX(leftHand, -0.5F, s);
        }

        float strike = entity.strike(partial);
        if (strike >= 0.0F) {
            boolean right = entity.strikeRight();
            float side = right ? 1.0F : -1.0F;
            ModelPart arm = right ? rightArm : leftArm;
            ModelPart fore = right ? rightForearm : leftForearm;
            ModelPart hand = right ? rightHand : leftHand;
            ModelPart other = right ? leftArm : rightArm;
            float raise = Anim.window(strike, 0.0F, 0.15F);
            float slash = Anim.window(strike, 0.15F, 0.38F);
            float settle = Anim.window(strike, 0.5F, 1.0F);
            float up = raise * (1.0F - slash);
            float through = slash * (1.0F - settle);
            Anim.blendRotation(arm, -2.6F, 0.0F, side * 0.6F, up);
            Anim.blendRotation(arm, -0.7F, 0.0F, -side * 0.6F, through);
            Anim.blendX(fore, -1.0F, up);
            Anim.blendX(fore, -0.25F, through);
            Anim.blendX(hand, -0.5F, up);
            Anim.blendX(hand, 0.6F, through);
            Anim.blendRotation(other, 0.3F, 0.0F, -side * 0.4F, through);
            torso.yRot += side * (-0.35F * up + 0.55F * through);
            torso.xRot += 0.2F * through;
            jaw.xRot += 0.5F * (up + through);
        }
    }

    private void squat(float amount) {
        if (amount <= 0.0F) {
            return;
        }
        float drop = 10.0F * (Mth.cos(0.45F) - Mth.cos(0.45F + 0.6F * amount)) + 10.0F * (Mth.cos(0.5F) - Mth.cos(0.5F + 0.4F * amount));
        hips.y += drop;
        rightLeg.y += drop;
        leftLeg.y += drop;
        rightLeg.xRot -= 0.6F * amount;
        leftLeg.xRot -= 0.6F * amount;
        rightShin.xRot += 1.0F * amount;
        leftShin.xRot += 1.0F * amount;
        rightFoot.xRot -= 0.4F * amount;
        leftFoot.xRot -= 0.4F * amount;
    }
}
