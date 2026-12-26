package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Bandit;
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
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.EnumSet;
import java.util.Set;

public class BanditModel extends HumanoidModel<Bandit> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("bandit"), "main");
    public static final float KNEE_Y = 6.0F;
    public static final float KNEE_Z = -2.0F;
    public static final float ELBOW_Y = 4.0F;
    public static final float ELBOW_Z = 2.0F;
    private static final Set<Direction> UPPER = EnumSet.of(Direction.DOWN, Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST);
    private static final Set<Direction> LOWER = EnumSet.of(Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST);
    private static final CubeDeformation CLOTH = new CubeDeformation(0.25F);
    private static final float KNEEL_DROP = 6.0F;
    private static final float SIT_DROP = 10.5F;

    public final ModelPart rightForearm;
    public final ModelPart leftForearm;
    public final ModelPart rightShin;
    public final ModelPart leftShin;
    private final ModelPart[] parts;
    private final Quaternionf turn = new Quaternionf();
    private final Quaternionf base = new Quaternionf();
    private final Vector3f euler = new Vector3f();

    private float aim;
    private float kneel;
    private float sit;
    private float talk;
    private float recoil;
    private float grab;
    private float seed;
    private int style;
    private float lean;
    private float twist;
    private boolean gun;

    public BanditModel(ModelPart root) {
        super(root);
        rightForearm = rightArm.getChild("right_forearm");
        leftForearm = leftArm.getChild("left_forearm");
        rightShin = rightLeg.getChild("right_shin");
        leftShin = leftLeg.getChild("left_shin");
        parts = new ModelPart[]{head, hat, body, rightArm, leftArm, rightLeg, leftLeg, rightForearm, leftForearm, rightShin, leftShin};
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F), PartPose.ZERO);
        root.addOrReplaceChild("hat",
                CubeListBuilder.create().texOffs(32, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F, new CubeDeformation(0.5F)), PartPose.ZERO);
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(64, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F)
                .texOffs(88, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, CLOTH), PartPose.ZERO);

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
                .texOffs(32, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, KNEE_Y, KNEE_Z));

        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(48, 26).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, UPPER)
                .texOffs(64, 26).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(1.9F, 12.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(80, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, LOWER)
                .texOffs(96, 26).addBox(-2.0F, 0.0F, 0.0F, 4.0F, 6.0F, 4.0F, CLOTH), PartPose.offset(0.0F, KNEE_Y, KNEE_Z));
        return LayerDefinition.create(mesh, 128, 64);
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
        gun = style >= Bandit.PISTOL;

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

    private void carry(float speed, float phase, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        float sway = Mth.cos(phase) * 0.06F * speed;
        if (style == Bandit.PISTOL) {
            Anim.blendRotation(rightArm, -0.22F + sway, -0.08F, 0.08F, weight);
            Anim.blendRotation(rightForearm, -0.5F, 0.1F, 0.0F, weight);
            return;
        }
        rifleCarry(sway, weight);
        twist += 0.1F * weight;
    }

    private void rifleCarry(float sway, float weight) {
        Anim.blendRotation(rightArm, -0.1F + sway, 0.0F, 0.0F, weight);
        Anim.blendRotation(rightForearm, -1.1F, -0.7F, 0.0F, weight);
        Anim.blendRotation(leftArm, -0.7F + sway, 0.45F, 0.0F, weight);
        Anim.blendRotation(leftForearm, -0.45F, 0.3F, 0.0F, weight);
    }

    private void aimGun(float pitch, float yaw, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        if (style == Bandit.PISTOL) {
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
        Anim.blendRotation(rightLeg, -1.85F, 0.26F, 0.0F, weight);
        Anim.blendRotation(leftLeg, -1.85F, -0.26F, 0.0F, weight);
        Anim.blendRotation(rightShin, 0.95F, 0.0F, 0.0F, weight);
        Anim.blendRotation(leftShin, 0.95F, 0.0F, 0.0F, weight);
        if (style == Bandit.RIFLE) {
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

    private void swing(float progress) {
        float turn = Mth.sin(Mth.sqrt(progress) * Mth.TWO_PI) * 0.2F;
        twist += turn;
        float eased = 1.0F - (1.0F - progress) * (1.0F - progress) * (1.0F - progress) * (1.0F - progress);
        float lift = Mth.sin(eased * Mth.PI);
        float drop = Mth.sin(progress * Mth.PI) * -(head.xRot - 0.7F) * 0.75F;
        rightArm.xRot -= lift * 1.2F + drop;
        rightArm.yRot += turn * 2.0F;
        rightArm.zRot += Mth.sin(progress * Mth.PI) * -0.4F;
        rightForearm.xRot -= Mth.sin(Mth.sqrt(progress) * Mth.PI) * 0.7F;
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
            arm.xRot += lean * 0.5F * (1.0F - aim);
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
        poseStack.translate(0.0F, -ELBOW_Y / 16.0F, -ELBOW_Z / 16.0F);
    }
}
