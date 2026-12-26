package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Survivor;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.Pose;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.EnumSet;
import java.util.Set;

public class SurvivorModel extends HumanoidModel<Survivor> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("survivor"), "main");
    public static final ModelLayerLocation MALE_LAYER = new ModelLayerLocation(DeadMeridian.id("survivor_male"), "main");
    private static final Set<Direction> UPPER = EnumSet.of(Direction.DOWN,
            Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST);
    private static final Set<Direction> LOWER = EnumSet.of(Direction.UP,
            Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST);
    private static final float ELBOW_Y = 4.0F;
    private static final float ELBOW_Z = 2.0F;
    private static final CubeDeformation CLOTH = new CubeDeformation(0.25F);
    private static final float SIT_DROP = 10.5F;
    private static final float KNEEL_DROP = 6.0F;
    private static final float BOTH_KNEES_DROP = 6.0F;

    public final ModelPart rightForearm;
    public final ModelPart leftForearm;
    public final ModelPart rightShin;
    public final ModelPart leftShin;
    private final ModelPart bust;
    private final ModelPart[] parts;
    private final Quaternionf turn = new Quaternionf();
    private final Quaternionf base = new Quaternionf();
    private final Vector3f euler = new Vector3f();

    private float aim;
    private float kneel;
    private float sit;
    private float talk;
    private float recoil;
    private float act;
    private float sneak;
    private Survivor.Act pose = Survivor.Act.NONE;
    private float seed;
    private int style;
    private float lean;
    private float twist;
    private float drop;
    private boolean gun;

    private final boolean male;

    public SurvivorModel(ModelPart root) {
        this(root, false);
    }

    public SurvivorModel(ModelPart root, boolean male) {
        super(root);
        this.male = male;
        rightForearm = rightArm.getChild("right_forearm");
        leftForearm = leftArm.getChild("left_forearm");
        rightShin = rightLeg.getChild("right_shin");
        leftShin = leftLeg.getChild("left_shin");
        bust = body.getChild("bust");
        parts = new ModelPart[]{head, hat, body, bust, rightArm, leftArm, rightLeg, leftLeg, rightForearm, leftForearm, rightShin, leftShin};
    }

    public static LayerDefinition createMaleLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F), PartPose.ZERO);
        root.addOrReplaceChild("hat",
                CubeListBuilder.create().texOffs(32, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F, new CubeDeformation(0.5F)), PartPose.ZERO);
        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(64, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F)
                .texOffs(88, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, CLOTH), PartPose.ZERO);
        body.addOrReplaceChild("bust", CubeListBuilder.create(), PartPose.ZERO);
        PartDefinition rightArm = root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(112, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 6.0F, 4.0F, UPPER)
                .texOffs(0, 16).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(-5.0F, 2.0F, 0.0F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(16, 16).addBox(-3.0F, 0.0F, -4.0F, 4.0F, 6.0F, 4.0F, LOWER)
                .texOffs(32, 16).addBox(-3.0F, 0.0F, -4.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, ELBOW_Y, ELBOW_Z));
        PartDefinition leftArm = root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(48, 16).addBox(-1.0F, -2.0F, -2.0F, 4.0F, 6.0F, 4.0F, UPPER)
                .texOffs(64, 16).addBox(-1.0F, -2.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(5.0F, 2.0F, 0.0F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(80, 16).addBox(-1.0F, 0.0F, -4.0F, 4.0F, 6.0F, 4.0F, LOWER)
                .texOffs(96, 16).addBox(-1.0F, 0.0F, -4.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, ELBOW_Y, ELBOW_Z));
        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(112, 16).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, UPPER)
                .texOffs(0, 26).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(-1.9F, 12.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(16, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, LOWER)
                .texOffs(32, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, 6.0F, -2.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(48, 26).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, UPPER)
                .texOffs(64, 26).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(1.9F, 12.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(80, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, LOWER)
                .texOffs(96, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, 6.0F, -2.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F), PartPose.ZERO);
        root.addOrReplaceChild("hat",
                CubeListBuilder.create().texOffs(32, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F, new CubeDeformation(0.45F)), PartPose.ZERO);
        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(64, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F)
                .texOffs(88, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, CLOTH), PartPose.ZERO);
        body.addOrReplaceChild("bust",
                CubeListBuilder.create().texOffs(0, 26).addBox(-3.5F, 0.0F, -0.9F, 7.0F, 3.0F, 2.0F).texOffs(18, 26)
                        .addBox(-3.5F, 0.0F, -0.9F, 7.0F, 3.0F, 2.0F, CLOTH), PartPose.offsetAndRotation(0.0F, 1.8F, -1.6F, -0.38F, 0.0F, 0.0F));

        PartDefinition rightArm = root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(0, 16).addBox(-2.0F, -2.0F, -2.0F, 3.0F, 6.0F, 4.0F)
                .texOffs(14, 16).addBox(-2.0F, -2.0F, -2.0F, 3.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(-5.0F, 2.0F, 0.0F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(28, 16).addBox(-2.0F, 0.0F, -4.0F, 3.0F, 6.0F, 4.0F)
                .texOffs(42, 16).addBox(-2.0F, 0.0F, -4.0F, 3.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, ELBOW_Y, ELBOW_Z));
        PartDefinition leftArm = root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(0, 16).mirror().addBox(-1.0F, -2.0F, -2.0F, 3.0F, 6.0F, 4.0F)
                .texOffs(14, 16).mirror().addBox(-1.0F, -2.0F, -2.0F, 3.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(5.0F, 2.0F, 0.0F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(28, 16).mirror().addBox(-1.0F, 0.0F, -4.0F, 3.0F, 6.0F, 4.0F)
                .texOffs(42, 16).mirror().addBox(-1.0F, 0.0F, -4.0F, 3.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, ELBOW_Y, ELBOW_Z));

        PartDefinition rightLeg = root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(56, 16).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F)
                .texOffs(72, 16).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(-1.9F, 12.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(88, 16).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F)
                .texOffs(104, 16).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, 6.0F, -2.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(56, 16).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F)
                .texOffs(72, 16).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(1.9F, 12.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(88, 16).mirror().addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F)
                .texOffs(104, 16).mirror().addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, 6.0F, -2.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    @Override
    public void prepareMobModel(Survivor survivor, float limbSwing, float limbSwingAmount, float partialTick) {
        super.prepareMobModel(survivor, limbSwing, limbSwingAmount, partialTick);
        aim = Anim.smooth(survivor.aimAmount(partialTick));
        kneel = Anim.smooth(survivor.kneelAmount(partialTick));
        sit = Anim.smooth(survivor.sitAmount(partialTick));
        talk = Anim.smooth(survivor.talkAmount(partialTick));
        recoil = survivor.recoilAmount(partialTick);
        act = Anim.smooth(survivor.actAmount(partialTick));
        pose = survivor.shownAct();
        sneak = survivor.getPose() == Pose.CROUCHING ? 1.0F : 0.0F;
        style = survivor.style();
        seed = Anim.seed(survivor);
        crouching = false;
    }

    @Override
    public void setupAnim(Survivor survivor, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        for (ModelPart part : parts) {
            part.resetPose();
        }
        lean = 0.0F;
        twist = 0.0F;
        drop = 0.0F;
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;
        float pitch = headPitch * Mth.DEG_TO_RAD;
        float still = Math.max(Math.max(kneel, sit), act);
        float rest = 1.0F - still;
        float speed = Math.min(limbSwingAmount, 1.0F) * rest;
        float run = Mth.clamp((limbSwingAmount - 0.55F) * 2.5F, 0.0F, 1.0F) * rest * (1.0F - sneak);
        float phase = limbSwing * 0.6662F + seed;
        float breath = ageInTicks * 0.07F + seed;
        gun = style >= Survivor.PISTOL;

        head.yRot = yaw * (1.0F - act * 0.6F);
        head.xRot = pitch * (1.0F - act * 0.6F);

        walk(phase, speed, run, breath, ageInTicks);
        if (gun) {
            carry(speed, phase, (1.0F - aim) * rest);
            aimGun(pitch, yaw, aim * rest);
        } else if (speed < 0.1F && talk < 0.1F && still < 0.05F && attackTime <= 0.0F) {
            idle(ageInTicks, 1.0F - speed * 10.0F);
        }
        if (sneak > 0.0F && still < 1.0F) {
            sneakPose(sneak * rest);
        }
        kneelPose(kneel * (1.0F - act));
        sitPose(sit * (1.0F - act));
        if (act > 0.0F) {
            captive(ageInTicks, act);
        }
        if (talk > 0.0F && act < 0.5F) {
            talkPose(ageInTicks, talk * (1.0F - act));
        }
        if (!gun && attackTime > 0.0F) {
            swing(attackTime);
        }
        if (recoil > 0.01F) {
            recoil(recoil);
        }
        drop += kneel * KNEEL_DROP * (1.0F - act) + sit * SIT_DROP * (1.0F - act);
        for (ModelPart part : new ModelPart[]{head, body, rightArm, leftArm, rightLeg, leftLeg}) {
            part.y += drop;
        }
        applyLean();
        applyTwist();
        hat.copyFrom(head);
    }

    private void walk(float phase, float speed, float run, float breath, float ageInTicks) {
        float swing = Mth.cos(phase);
        float liftRight = Math.max(0.0F, Mth.sin(phase));
        float liftLeft = Math.max(0.0F, -Mth.sin(phase));
        float stride = 0.55F + run * 0.32F;
        rightLeg.xRot = swing * stride * speed;
        leftLeg.xRot = -swing * stride * speed;
        rightShin.xRot = 0.04F + (0.1F + liftRight * (1.0F + run * 0.6F)) * speed;
        leftShin.xRot = 0.04F + (0.1F + liftLeft * (1.0F + run * 0.6F)) * speed;
        rightLeg.yRot = 0.02F;
        leftLeg.yRot = -0.02F;
        rightLeg.zRot = 0.02F;
        leftLeg.zRot = -0.02F;

        float bob = (1.0F + Mth.cos(phase * 2.0F)) * 0.5F * (0.6F + run * 0.7F) * speed;
        for (ModelPart part : new ModelPart[]{head, body, rightArm, leftArm, rightLeg, leftLeg}) {
            part.y += bob;
        }
        float sway = Mth.sin(phase) * 0.05F * speed * (1.0F - run);
        body.zRot += sway;
        head.zRot -= sway * 0.6F;
        lean += 0.03F * speed + 0.22F * run + Mth.sin(breath) * 0.01F;
        twist += swing * (0.09F + run * 0.05F) * speed;

        float armSwing = 0.45F + run * 0.5F;
        rightArm.xRot = -swing * armSwing * speed + Mth.sin(breath) * 0.02F;
        leftArm.xRot = swing * armSwing * speed + Mth.sin(breath + 0.6F) * 0.02F;
        rightArm.zRot = 0.1F + Mth.cos(ageInTicks * 0.09F) * 0.015F + Math.abs(swing) * 0.05F * speed;
        leftArm.zRot = -0.1F - Mth.cos(ageInTicks * 0.09F) * 0.015F - Math.abs(swing) * 0.05F * speed;
        rightForearm.xRot = -0.2F - Math.max(0.0F, -rightArm.xRot) * 0.7F - run * 1.0F;
        leftForearm.xRot = -0.2F - Math.max(0.0F, -leftArm.xRot) * 0.7F - run * 1.0F;
        head.y -= Mth.sin(phase * 2.0F) * 0.2F * speed;
    }

    private void idle(float ageInTicks, float weight) {
        float cycle = Mth.sin(ageInTicks * 0.008F + seed * 2.0F);
        float hip = Mth.clamp(cycle * 3.0F - 0.6F, 0.0F, 1.0F) * weight;
        float shift = Mth.clamp(-cycle * 3.0F - 1.2F, 0.0F, 1.0F) * weight;
        if (hip > 0.0F) {
            Anim.blendRotation(rightArm, 0.18F, 0.25F, 0.55F, hip);
            Anim.blendRotation(rightForearm, -1.15F, 0.0F, -0.55F, hip);
            body.zRot += 0.04F * hip;
            leftLeg.xRot -= 0.05F * hip;
            leftShin.xRot += 0.18F * hip;
            leftLeg.yRot -= 0.12F * hip;
            head.zRot -= 0.05F * hip;
        }
        if (shift > 0.0F) {
            Anim.blendRotation(rightArm, -0.55F, 0.35F, 0.1F, shift);
            Anim.blendRotation(rightForearm, -1.25F, 0.4F, 0.0F, shift);
            Anim.blendRotation(leftArm, -0.5F, -0.4F, -0.1F, shift);
            Anim.blendRotation(leftForearm, -1.3F, -0.45F, 0.0F, shift);
            rightShin.xRot += 0.12F * shift;
        }
    }

    private void sneakPose(float weight) {
        lean = Mth.lerp(weight, lean, 0.42F);
        rightLeg.xRot -= 0.35F * weight;
        leftLeg.xRot -= 0.35F * weight;
        rightShin.xRot += 0.6F * weight;
        leftShin.xRot += 0.6F * weight;
        rightArm.xRot -= 0.3F * weight;
        leftArm.xRot -= 0.3F * weight;
        rightForearm.xRot -= 0.5F * weight;
        leftForearm.xRot -= 0.5F * weight;
        drop += 2.2F * weight;
        head.xRot -= 0.25F * weight;
    }

    private void carry(float speed, float phase, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        float sway = Mth.cos(phase) * 0.06F * speed;
        if (style == Survivor.PISTOL) {
            Anim.blendRotation(rightArm, -0.22F + sway, -0.08F, 0.08F, weight);
            Anim.blendRotation(rightForearm, -0.5F, 0.1F, 0.0F, weight);
            return;
        }
        Anim.blendRotation(rightArm, -0.1F + sway, 0.0F, 0.0F, weight);
        Anim.blendRotation(rightForearm, -1.1F, -0.7F, 0.0F, weight);
        Anim.blendRotation(leftArm, -0.7F + sway, 0.45F, 0.0F, weight);
        Anim.blendRotation(leftForearm, -0.45F, 0.3F, 0.0F, weight);
        twist += 0.1F * weight;
    }

    private void aimGun(float pitch, float yaw, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        if (style == Survivor.PISTOL) {
            orient(rightArm, -1.53F, -0.1F, pitch, yaw, weight);
            Anim.blendRotation(rightForearm, -0.05F, 0.0F, 0.0F, weight);
            orient(leftArm, -1.58F, 0.8F, pitch, yaw, weight);
            Anim.blendRotation(leftForearm, -0.12F, 0.0F, 0.0F, weight);
            twist += 0.05F * weight;
            return;
        }
        orient(rightArm, -0.95F, 0.5F, pitch, yaw, weight);
        Anim.blendRotation(rightForearm, -0.9F, -0.9F, 0.0F, weight);
        orient(leftArm, -1.6F, 0.9F, pitch, yaw, weight);
        Anim.blendRotation(leftForearm, -0.1F, 0.0F, 0.0F, weight);
        head.zRot -= 0.08F * weight;
        twist += 0.3F * weight;
    }

    private void orient(ModelPart part, float x, float y, float pitch, float yaw, float weight) {
        turn.rotationY(yaw).rotateX(pitch).mul(base.rotationZYX(0.0F, y, x)).getEulerAnglesZYX(euler);
        Anim.blendRotation(part, euler.x, euler.y, euler.z, weight);
    }

    private void kneelPose(float weight) {
        if (weight <= 0.0F) {
            return;
        }
        Anim.blendRotation(rightLeg, -0.06F, 0.1F, 0.05F, weight);
        Anim.blendRotation(rightShin, Mth.HALF_PI, 0.0F, 0.0F, weight);
        Anim.blendRotation(leftLeg, -1.42F, -0.2F, -0.04F, weight);
        Anim.blendRotation(leftShin, 1.42F, 0.0F, 0.0F, weight);
        lean = Mth.lerp(weight, lean, 0.15F);
        twist = Mth.lerp(weight, twist, 0.25F);
    }

    private void sitPose(float weight) {
        if (weight <= 0.0F) {
            return;
        }
        Anim.blendRotation(rightLeg, -1.5F, 0.18F, 0.0F, weight);
        Anim.blendRotation(leftLeg, -1.5F, -0.12F, 0.0F, weight);
        Anim.blendRotation(rightShin, 1.6F, 0.0F, 0.0F, weight);
        Anim.blendRotation(leftShin, 1.35F, 0.0F, 0.0F, weight);
        if (gun && style == Survivor.RIFLE) {
            Anim.blendRotation(rightArm, -0.1F, 0.0F, 0.0F, weight);
            Anim.blendRotation(rightForearm, -1.1F, -0.7F, 0.0F, weight);
        } else {
            Anim.blendRotation(rightArm, -0.95F, -0.15F, 0.12F, weight);
            Anim.blendRotation(rightForearm, -0.55F, 0.0F, 0.0F, weight);
            Anim.blendRotation(leftArm, -0.95F, 0.15F, -0.12F, weight);
            Anim.blendRotation(leftForearm, -0.55F, 0.0F, 0.0F, weight);
        }
        lean = Mth.lerp(weight, lean, 0.12F);
        twist = Mth.lerp(weight, twist, 0.0F);
    }

    private void bothKnees(float weight) {
        Anim.blendRotation(rightLeg, 0.05F, 0.08F, 0.04F, weight);
        Anim.blendRotation(leftLeg, 0.05F, -0.08F, -0.04F, weight);
        Anim.blendRotation(rightShin, Mth.HALF_PI, 0.0F, 0.0F, weight);
        Anim.blendRotation(leftShin, Mth.HALF_PI, 0.0F, 0.0F, weight);
        drop += BOTH_KNEES_DROP * weight;
    }

    private void groundSit(float weight, float knees) {
        Anim.blendRotation(rightLeg, -1.55F + knees * 0.35F, 0.2F, 0.0F, weight);
        Anim.blendRotation(leftLeg, -1.55F + knees * 0.45F, -0.2F, 0.0F, weight);
        Anim.blendRotation(rightShin, knees * 2.2F + 0.05F, 0.0F, 0.0F, weight);
        Anim.blendRotation(leftShin, knees * 2.0F + 0.05F, 0.0F, 0.0F, weight);
        drop += SIT_DROP * weight;
    }

    private void captive(float ageInTicks, float w) {
        float tremble = Mth.sin(ageInTicks * 1.9F + seed) * 0.025F;
        float sob = Math.max(0.0F, Mth.sin(ageInTicks * 0.21F + seed)) * 0.06F;
        switch (pose) {
            case COWER -> {
                groundSit(w, 1.0F);
                Anim.blendRotation(rightArm, -1.0F, 0.35F, -0.15F, w);
                Anim.blendRotation(rightForearm, -1.3F, 0.0F, 0.0F, w);
                Anim.blendRotation(leftArm, -1.0F, -0.35F, 0.15F, w);
                Anim.blendRotation(leftForearm, -1.3F, 0.0F, 0.0F, w);
                lean = Mth.lerp(w, lean, 0.1F + sob);
                head.xRot = Mth.lerp(w, head.xRot, 0.45F + sob);
                head.yRot = Mth.lerp(w, head.yRot, head.yRot * 0.3F);
                head.zRot += tremble * w;
            }
            case SURRENDER -> {
                bothKnees(w);
                Anim.blendRotation(rightArm, -2.75F + tremble, 0.1F, -0.35F, w);
                Anim.blendRotation(rightForearm, -0.65F, 0.0F, 0.0F, w);
                Anim.blendRotation(leftArm, -2.75F - tremble, -0.1F, 0.35F, w);
                Anim.blendRotation(leftForearm, -0.65F, 0.0F, 0.0F, w);
                lean = Mth.lerp(w, lean, 0.05F);
                head.xRot = Mth.lerp(w, head.xRot, 0.25F);
            }
            case DEFEND -> {
                Anim.blendRotation(rightArm, -1.7F, -0.45F, 0.0F, w);
                Anim.blendRotation(rightForearm, -1.4F, 0.0F, 0.0F, w);
                Anim.blendRotation(leftArm, -1.5F, 0.45F, 0.0F, w);
                Anim.blendRotation(leftForearm, -1.5F, 0.0F, 0.0F, w);
                lean = Mth.lerp(w, lean, -0.18F);
                head.xRot = Mth.lerp(w, head.xRot, 0.3F);
            }
            case STRUGGLE -> {
                float tug = Mth.sin(ageInTicks * 0.35F + seed);
                Anim.blendRotation(rightArm, -1.35F + tug * 0.12F, 0.2F, 0.05F, w);
                Anim.blendRotation(rightForearm, -0.15F, 0.0F, 0.0F, w);
                Anim.blendRotation(leftArm, -1.05F, -0.5F, -0.25F, w);
                Anim.blendRotation(leftForearm, -1.35F + tug * 0.2F, 0.0F, 0.0F, w);
                Anim.blendRotation(rightLeg, -0.35F, 0.05F, 0.0F, w);
                Anim.blendRotation(rightShin, 0.3F, 0.0F, 0.0F, w);
                Anim.blendRotation(leftLeg, 0.4F, -0.05F, 0.0F, w);
                Anim.blendRotation(leftShin, 0.15F, 0.0F, 0.0F, w);
                lean = Mth.lerp(w, lean, -0.25F - tug * 0.05F);
                twist = Mth.lerp(w, twist, 0.25F + tug * 0.1F);
                head.yRot = Mth.lerp(w, head.yRot, -0.55F + tug * 0.15F);
                head.xRot = Mth.lerp(w, head.xRot, 0.15F);
            }
            case TIED -> {
                bothKnees(w);
                Anim.blendRotation(rightArm, 0.55F + tremble, -0.2F, 0.25F, w);
                Anim.blendRotation(rightForearm, -1.2F, 0.6F, 0.0F, w);
                Anim.blendRotation(leftArm, 0.55F - tremble, 0.2F, -0.25F, w);
                Anim.blendRotation(leftForearm, -1.2F, -0.6F, 0.0F, w);
                lean = Mth.lerp(w, lean, 0.18F + sob);
                head.xRot = Mth.lerp(w, head.xRot, 0.4F);
            }
            case HURT -> {
                groundSit(w, 0.15F);
                Anim.blendRotation(rightArm, -0.45F, -0.2F, 0.25F, w);
                Anim.blendRotation(rightForearm, -1.5F, -0.5F, 0.0F, w);
                Anim.blendRotation(leftArm, 0.35F, 0.0F, -0.45F, w);
                Anim.blendRotation(leftForearm, -0.2F, 0.0F, 0.0F, w);
                lean = Mth.lerp(w, lean, -0.32F);
                head.xRot = Mth.lerp(w, head.xRot, 0.2F + sob);
                head.zRot += (0.22F + tremble) * w;
                body.zRot += 0.06F * w;
            }
            case BEG -> {
                bothKnees(w);
                float shake = Mth.sin(ageInTicks * 0.5F + seed) * 0.08F;
                Anim.blendRotation(rightArm, -1.1F + shake, -0.45F, 0.0F, w);
                Anim.blendRotation(rightForearm, -0.9F, 0.35F, 0.0F, w);
                Anim.blendRotation(leftArm, -1.1F + shake, 0.45F, 0.0F, w);
                Anim.blendRotation(leftForearm, -0.9F, -0.35F, 0.0F, w);
                lean = Mth.lerp(w, lean, 0.12F);
                head.xRot = Mth.lerp(w, head.xRot, -0.15F + sob);
            }
            default -> {
            }
        }
    }

    private void talkPose(float ageInTicks, float weight) {
        float t = ageInTicks * 0.15F + seed;
        float speaking = Mth.clamp(0.5F + Mth.sin(ageInTicks * 0.04F + seed * 3.0F) * 0.9F, 0.0F, 1.0F) * weight;
        float listening = weight - speaking;
        boolean useLeft = gun || seed % 2.0F > 1.0F;
        ModelPart arm = useLeft ? leftArm : rightArm;
        ModelPart forearm = useLeft ? leftForearm : rightForearm;
        float side = useLeft ? -1.0F : 1.0F;
        arm.xRot += (-0.3F + Mth.sin(t) * 0.15F) * speaking;
        arm.zRot += side * (0.1F + Mth.sin(t * 0.7F) * 0.06F) * speaking;
        forearm.xRot += (-0.7F + Mth.sin(t * 1.6F + 1.3F) * 0.3F) * speaking;
        forearm.yRot += side * Mth.sin(t * 0.9F) * 0.3F * speaking;
        head.xRot += Mth.sin(t * 2.1F) * 0.05F * speaking + Math.max(0.0F, Mth.sin(t * 0.8F)) * 0.1F * listening;
        head.zRot += Mth.sin(t * 0.6F) * 0.08F * weight;
        twist += Mth.sin(t * 0.45F) * 0.05F * speaking;
    }

    private void swing(float progress) {
        float turnAmount = Mth.sin(Mth.sqrt(progress) * Mth.TWO_PI) * 0.2F;
        twist += turnAmount;
        float eased = 1.0F - (1.0F - progress) * (1.0F - progress) * (1.0F - progress) * (1.0F - progress);
        float lift = Mth.sin(eased * Mth.PI);
        float dropArm = Mth.sin(progress * Mth.PI) * -(head.xRot - 0.7F) * 0.75F;
        rightArm.xRot -= lift * 1.2F + dropArm;
        rightArm.yRot += turnAmount * 2.0F;
        rightArm.zRot += Mth.sin(progress * Mth.PI) * -0.4F;
        rightForearm.xRot -= Mth.sin(Mth.sqrt(progress) * Mth.PI) * 0.7F;
    }

    private void recoil(float amount) {
        rightArm.xRot -= 0.2F * amount;
        leftArm.xRot -= 0.16F * amount;
        rightForearm.xRot -= 0.06F * amount;
        head.xRot -= 0.05F * amount;
        lean -= 0.06F * amount;
    }

    private void applyLean() {
        float neckZ = -12.0F * Mth.sin(lean);
        float neckY = 12.0F * (1.0F - Mth.cos(lean));
        body.xRot += lean;
        body.z += neckZ;
        body.y += neckY;
        head.z += neckZ;
        head.y += neckY;
        float shoulder = 10.0F / 12.0F;
        for (ModelPart arm : new ModelPart[]{rightArm, leftArm}) {
            arm.z += neckZ * shoulder;
            arm.y += neckY * shoulder;
            arm.xRot += lean * 0.5F * (1.0F - aim) * (1.0F - act);
        }
    }

    private void applyTwist() {
        if (twist == 0.0F) {
            return;
        }
        body.yRot += twist;
        float sin = Mth.sin(twist);
        float cos = Mth.cos(twist);
        float rz = rightArm.z;
        float lz = leftArm.z;
        rightArm.z = rz + sin * 5.0F;
        rightArm.x = -cos * 5.0F;
        leftArm.z = lz - sin * 5.0F;
        leftArm.x = cos * 5.0F;
        if (!gun) {
            rightArm.yRot += twist;
            leftArm.yRot += twist;
        }
    }

    @Override
    public void translateToHand(HumanoidArm side, PoseStack poseStack) {
        ModelPart arm = side == HumanoidArm.RIGHT ? rightArm : leftArm;
        ModelPart forearm = side == HumanoidArm.RIGHT ? rightForearm : leftForearm;
        arm.translateAndRotate(poseStack);
        forearm.translateAndRotate(poseStack);
        poseStack.translate((male ? 0.0F : side == HumanoidArm.RIGHT ? 0.5F : -0.5F) / 16.0F, -ELBOW_Y / 16.0F, -ELBOW_Z / 16.0F);
    }
}
