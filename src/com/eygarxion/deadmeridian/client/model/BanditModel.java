package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.util.Mth;

public class BanditModel extends PersonModel<Bandit> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("bandit"), "main");

    private final ModelPart[] parts;

    private float grab;

    public BanditModel(ModelPart root) {
        super(root);
        parts = new ModelPart[]{head, hat, body, rightArm, leftArm, rightLeg, leftLeg, rightForearm, leftForearm, rightShin, leftShin};
    }

    public static LayerDefinition createBodyLayer() {
        return LayerDefinition.create(person(), 128, 64);
    }

    @Override
    public void prepareMobModel(Bandit bandit, float limbSwing, float limbSwingAmount, float partialTick) {
        super.prepareMobModel(bandit, limbSwing, limbSwingAmount, partialTick);
        aim = Anim.smooth(bandit.aimAmount(partialTick));
        kneel = Anim.smooth(bandit.kneelAmount(partialTick));
        sit = Anim.smooth(bandit.sitAmount(partialTick));
        talk = Anim.smooth(bandit.talkAmount(partialTick));
        recoil = bandit.recoilAmount(partialTick);
        grab = Anim.smooth(bandit.grabAmount(partialTick));
        style = bandit.style();
        seed = Anim.seed(bandit);
        crouching = false;
    }

    @Override
    public void setupAnim(Bandit bandit, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        for (ModelPart part : parts) {
            part.resetPose();
        }
        lean = 0.0F;
        twist = 0.0F;
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;
        float pitch = headPitch * Mth.DEG_TO_RAD;
        float rest = 1.0F - Math.max(kneel, sit);
        float speed = Math.min(limbSwingAmount, 1.0F) * rest;
        float run = Mth.clamp((limbSwingAmount - 0.55F) * 2.5F, 0.0F, 1.0F) * rest;
        float phase = limbSwing * 0.6662F + seed;
        float breath = ageInTicks * 0.07F + seed;
        gun = style >= PISTOL;

        head.yRot = yaw;
        head.xRot = pitch;

        walk(phase, speed, run, breath, ageInTicks);
        if (gun) {
            carry(speed, phase, 1.0F - aim);
            aimGun(pitch, yaw, aim);
        }
        kneelPose(kneel);
        sitPose(sit);
        if (talk > 0.0F) {
            talkPose(ageInTicks, talk);
        }
        if (!gun && attackTime > 0.0F) {
            swing(attackTime);
        }
        if (recoil > 0.01F) {
            recoil(recoil);
        }
        if (grab > 0.0F) {
            grabPose(ageInTicks, grab);
        }
        float drop = kneel * KNEEL_DROP + sit * SIT_DROP;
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
        float stride = 0.62F + run * 0.3F;
        rightLeg.xRot = swing * stride * speed;
        leftLeg.xRot = -swing * stride * speed;
        rightShin.xRot = 0.04F + (0.1F + liftRight * (1.0F + run * 0.6F)) * speed;
        leftShin.xRot = 0.04F + (0.1F + liftLeft * (1.0F + run * 0.6F)) * speed;
        rightLeg.yRot = 0.04F;
        leftLeg.yRot = -0.04F;

        float bob = (1.0F + Mth.cos(phase * 2.0F)) * 0.5F * (0.8F + run * 0.7F) * speed;
        for (ModelPart part : new ModelPart[]{head, body, rightArm, leftArm, rightLeg, leftLeg}) {
            part.y += bob;
        }
        lean += 0.04F * speed + 0.2F * run + Mth.sin(breath) * 0.012F;
        twist += swing * (0.07F + run * 0.06F) * speed;

        float armSwing = 0.55F + run * 0.4F;
        rightArm.xRot = -swing * armSwing * speed + Mth.sin(breath) * 0.025F;
        leftArm.xRot = swing * armSwing * speed + Mth.sin(breath + 0.6F) * 0.025F;
        rightArm.zRot = 0.07F + Mth.cos(ageInTicks * 0.09F) * 0.02F;
        leftArm.zRot = -0.07F - Mth.cos(ageInTicks * 0.09F) * 0.02F;
        rightForearm.xRot = -0.14F - Math.max(0.0F, -rightArm.xRot) * 0.6F - run * 0.9F;
        leftForearm.xRot = -0.14F - Math.max(0.0F, -leftArm.xRot) * 0.6F - run * 0.9F;

        float idle = (1.0F - speed) * Mth.clamp(Mth.sin(ageInTicks * 0.011F + seed) * 3.0F - 1.5F, 0.0F, 1.0F);
        leftShin.xRot += idle * 0.16F;
        leftLeg.xRot -= idle * 0.06F;
        leftLeg.yRot -= idle * 0.08F;
        body.zRot += idle * 0.025F;
        head.y -= Mth.sin(phase * 2.0F) * 0.25F * speed;
    }

    private void sitPose(float weight) {
        if (weight <= 0.0F) {
            return;
        }
        Anim.blendRotation(rightLeg, -1.85F, 0.26F, 0.0F, weight);
        Anim.blendRotation(leftLeg, -1.85F, -0.26F, 0.0F, weight);
        Anim.blendRotation(rightShin, 0.95F, 0.0F, 0.0F, weight);
        Anim.blendRotation(leftShin, 0.95F, 0.0F, 0.0F, weight);
        if (style == RIFLE) {
            rifleCarry(0.0F, weight);
        } else {
            Anim.blendRotation(rightArm, -0.82F, -0.12F, 0.1F, weight);
            Anim.blendRotation(rightForearm, -0.48F, 0.0F, 0.0F, weight);
            Anim.blendRotation(leftArm, -0.82F, 0.12F, -0.1F, weight);
            Anim.blendRotation(leftForearm, -0.48F, 0.0F, 0.0F, weight);
        }
        lean = Mth.lerp(weight, lean, 0.16F);
        twist = Mth.lerp(weight, twist, 0.0F);
    }

    private void talkPose(float ageInTicks, float weight) {
        float t = ageInTicks * 0.15F + seed;
        float speaking = Mth.clamp(0.5F + Mth.sin(ageInTicks * 0.04F + seed * 3.0F) * 0.9F, 0.0F, 1.0F) * weight;
        float listening = weight - speaking;
        boolean useLeft = gun || seed % 2.0F > 1.0F;
        ModelPart arm = useLeft ? leftArm : rightArm;
        ModelPart forearm = useLeft ? leftForearm : rightForearm;
        float side = useLeft ? -1.0F : 1.0F;
        arm.xRot += (-0.32F + Mth.sin(t) * 0.16F) * speaking;
        arm.zRot += side * (0.12F + Mth.sin(t * 0.7F) * 0.06F) * speaking;
        forearm.xRot += (-0.75F + Mth.sin(t * 1.6F + 1.3F) * 0.32F) * speaking;
        forearm.yRot += side * Mth.sin(t * 0.9F) * 0.35F * speaking;
        forearm.zRot += side * Mth.cos(t * 1.2F) * 0.15F * speaking;
        head.xRot += Mth.sin(t * 2.1F) * 0.05F * speaking + Math.max(0.0F, Mth.sin(t * 0.8F)) * 0.12F * listening;
        head.zRot += Mth.sin(t * 0.6F) * 0.06F * weight;
        twist += Mth.sin(t * 0.45F) * 0.05F * speaking;
    }

    private void grabPose(float ageInTicks, float weight) {
        float tug = Mth.sin(ageInTicks * 0.35F) * 0.08F;
        Anim.blendRotation(leftArm, -1.25F + tug, -0.25F, -0.05F, weight);
        Anim.blendRotation(leftForearm, -0.25F, 0.0F, 0.0F, weight);
        if (!gun) {
            Anim.blendRotation(rightArm, -0.35F, 0.2F, 0.15F, weight);
            Anim.blendRotation(rightForearm, -0.9F, 0.0F, 0.0F, weight);
        }
        lean = Mth.lerp(weight, lean, 0.08F - tug * 0.5F);
        twist = Mth.lerp(weight, twist, -0.2F);
    }
}
