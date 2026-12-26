package com.eygarxion.deadmeridian.client.model;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.EnumSet;
import java.util.Set;

public abstract class PersonModel<T extends LivingEntity> extends HumanoidModel<T> {
    public static final float KNEE_Y = 6.0F;
    public static final float KNEE_Z = -2.0F;
    public static final float ELBOW_Y = 4.0F;
    public static final float ELBOW_Z = 2.0F;
    protected static final Set<Direction> UPPER = EnumSet.of(Direction.DOWN, Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST);
    protected static final Set<Direction> LOWER = EnumSet.of(Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.EAST, Direction.WEST);
    protected static final CubeDeformation CLOTH = new CubeDeformation(0.25F);
    protected static final float KNEEL_DROP = 6.0F;
    protected static final float SIT_DROP = 10.5F;
    protected static final int PISTOL = 2;
    protected static final int RIFLE = 3;

    public final ModelPart rightForearm;
    public final ModelPart leftForearm;
    public final ModelPart rightShin;
    public final ModelPart leftShin;
    private final Quaternionf turn = new Quaternionf();
    private final Quaternionf base = new Quaternionf();
    private final Vector3f euler = new Vector3f();

    protected float aim;
    protected float kneel;
    protected float sit;
    protected float talk;
    protected float recoil;
    protected float act;
    protected float seed;
    protected int style;
    protected float lean;
    protected float twist;
    protected boolean gun;

    protected PersonModel(ModelPart root) {
        super(root);
        rightForearm = rightArm.getChild("right_forearm");
        leftForearm = leftArm.getChild("left_forearm");
        rightShin = rightLeg.getChild("right_shin");
        leftShin = leftLeg.getChild("left_shin");
    }

    protected static MeshDefinition person() {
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
        return mesh;
    }

    protected void carry(float speed, float phase, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        float sway = Mth.cos(phase) * 0.06F * speed;
        if (style == PISTOL) {
            Anim.blendRotation(rightArm, -0.22F + sway, -0.08F, 0.08F, weight);
            Anim.blendRotation(rightForearm, -0.5F, 0.1F, 0.0F, weight);
            return;
        }
        rifleCarry(sway, weight);
        twist += 0.1F * weight;
    }

    protected void rifleCarry(float sway, float weight) {
        Anim.blendRotation(rightArm, -0.1F + sway, 0.0F, 0.0F, weight);
        Anim.blendRotation(rightForearm, -1.1F, -0.7F, 0.0F, weight);
        Anim.blendRotation(leftArm, -0.7F + sway, 0.45F, 0.0F, weight);
        Anim.blendRotation(leftForearm, -0.45F, 0.3F, 0.0F, weight);
    }

    protected void aimGun(float pitch, float yaw, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        if (style == PISTOL) {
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

    protected void kneelPose(float weight) {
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

    protected void swing(float progress) {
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

    protected void recoil(float amount) {
        rightArm.xRot -= 0.2F * amount;
        leftArm.xRot -= 0.16F * amount;
        rightForearm.xRot -= 0.06F * amount;
        head.xRot -= 0.05F * amount;
        lean -= 0.06F * amount;
    }

    protected void applyLean() {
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

    protected void applyTwist() {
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

    protected float handShift(HumanoidArm side) {
        return 0.0F;
    }

    @Override
    public void translateToHand(HumanoidArm side, PoseStack poseStack) {
        ModelPart arm = side == HumanoidArm.RIGHT ? rightArm : leftArm;
        ModelPart forearm = side == HumanoidArm.RIGHT ? rightForearm : leftForearm;
        arm.translateAndRotate(poseStack);
        forearm.translateAndRotate(poseStack);
        poseStack.translate(handShift(side) / 16.0F, -ELBOW_Y / 16.0F, -ELBOW_Z / 16.0F);
    }
}
