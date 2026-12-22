package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Screamer;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class ScreamerModel extends HierarchicalModel<Screamer> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("screamer"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart head;
    private final ModelPart skull;
    private final ModelPart backHair;
    private final ModelPart rightLock;
    private final ModelPart leftLock;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart leftLeg;

    public ScreamerModel(ModelPart model) {
        root = model.getChild("root");
        body = root.getChild("body");
        head = body.getChild("head");
        skull = head.getChild("skull");
        backHair = skull.getChild("back_hair");
        rightLock = skull.getChild("right_lock");
        leftLock = skull.getChild("left_lock");
        rightArm = body.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = body.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = root.getChild("right_leg");
        leftLeg = root.getChild("left_leg");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));

        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(36, 14).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 8.0F, 3.0F)
                .texOffs(44, 44).addBox(-1.5F, 7.0F, -2.5F, 3.0F, 1.0F, 1.0F), PartPose.offset(-1.5F, -8.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(36, 14).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 8.0F, 3.0F)
                .texOffs(44, 44).mirror().addBox(-1.5F, 7.0F, -2.5F, 3.0F, 1.0F, 1.0F), PartPose.offset(1.5F, -8.0F, 0.0F));

        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-3.0F, -8.0F, -2.0F, 6.0F, 8.0F, 4.0F)
                .texOffs(0, 36).addBox(-3.5F, -2.0F, -2.5F, 7.0F, 3.0F, 5.0F)
                .texOffs(30, 36).addBox(-2.5F, -8.5F, -2.5F, 5.0F, 1.0F, 5.0F)
                .texOffs(32, 44).addBox(-1.0F, -5.0F, -2.4F, 2.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -8.0F, 0.0F));

        PartDefinition head = body.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(12, 25).addBox(-4.0F, -2.0F, -4.0F, 8.0F, 2.0F, 8.0F), PartPose.offset(0.0F, -8.0F, 0.0F));
        PartDefinition skull = head.addOrReplaceChild("skull", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, -6.0F, -7.5F, 8.0F, 6.0F, 8.0F)
                .texOffs(0, 14).addBox(-4.5F, -6.5F, -8.0F, 9.0F, 2.0F, 9.0F)
                .texOffs(48, 14).addBox(-4.5F, -5.0F, -4.5F, 1.0F, 6.0F, 5.0F)
                .texOffs(0, 25).addBox(3.5F, -5.0F, -4.5F, 1.0F, 6.0F, 5.0F)
                .texOffs(8, 44).addBox(-4.0F, -5.0F, -8.0F, 3.0F, 2.0F, 1.0F)
                .texOffs(52, 44).addBox(1.5F, -5.0F, -8.0F, 2.0F, 1.0F, 1.0F)
                .texOffs(0, 49).addBox(-1.0F, -4.5F, -8.0F, 1.0F, 1.0F, 1.0F)
                .texOffs(38, 44).addBox(3.6F, -5.5F, -5.5F, 1.0F, 1.0F, 2.0F), PartPose.offset(0.0F, -2.0F, 3.5F));
        skull.addOrReplaceChild("back_hair", CubeListBuilder.create()
                .texOffs(44, 25).addBox(-4.0F, 0.0F, 0.0F, 8.0F, 9.0F, 1.0F)
                .texOffs(58, 44).addBox(-3.0F, 9.0F, 0.0F, 2.0F, 1.0F, 1.0F)
                .texOffs(16, 44).addBox(1.0F, 9.0F, 0.0F, 3.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -5.0F, 0.0F));
        skull.addOrReplaceChild("right_lock", CubeListBuilder.create()
                .texOffs(24, 36).addBox(-0.5F, 0.0F, -0.5F, 1.0F, 6.0F, 2.0F), PartPose.offset(-4.0F, 1.0F, -3.5F));
        skull.addOrReplaceChild("left_lock", CubeListBuilder.create()
                .texOffs(58, 36).addBox(-0.5F, 0.0F, -0.5F, 1.0F, 4.0F, 2.0F), PartPose.offset(4.0F, 1.0F, -3.5F));

        PartDefinition rightArm = body.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(50, 36).addBox(-1.0F, -0.5F, -1.0F, 2.0F, 4.0F, 2.0F), PartPose.offset(-4.0F, -7.5F, 0.0F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(0, 44).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(24, 44).addBox(-1.0F, 3.0F, -1.5F, 2.0F, 1.0F, 2.0F), PartPose.offset(0.0F, 3.5F, 0.0F));
        PartDefinition leftArm = body.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(50, 36).mirror().addBox(-1.0F, -0.5F, -1.0F, 2.0F, 4.0F, 2.0F), PartPose.offset(4.0F, -7.5F, 0.0F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(0, 44).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 3.0F, 2.0F)
                .texOffs(24, 44).mirror().addBox(-1.0F, 3.0F, -1.5F, 2.0F, 1.0F, 2.0F), PartPose.offset(0.0F, 3.5F, 0.0F));

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Screamer entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        float partial = ageInTicks - entity.tickCount;
        float seed = Anim.seed(entity);
        float amount = Math.min(limbSwingAmount, 1.0F);
        float swing = Mth.cos(limbSwing * 0.9F);
        float yaw = netHeadYaw * Mth.DEG_TO_RAD * 0.6F;

        head.yRot = yaw;
        head.xRot = 0.35F + headPitch * Mth.DEG_TO_RAD * 0.4F;
        head.zRot = Mth.sin(ageInTicks * 0.03F + seed) * 0.08F;
        rightLeg.xRot = swing * 0.8F * amount;
        leftLeg.xRot = -swing * 0.8F * amount;
        rightLeg.yRot = 0.12F;
        leftLeg.yRot = -0.08F;
        rightArm.xRot = -swing * 0.5F * amount;
        leftArm.xRot = swing * 0.5F * amount;
        rightArm.zRot = 0.08F;
        leftArm.zRot = -0.08F;
        rightForearm.xRot = -0.25F;
        leftForearm.xRot = -0.25F;
        body.xRot = 0.08F;

        float sob = Mth.sin(ageInTicks * 0.9F) * Mth.clamp(Mth.sin(ageInTicks * 0.07F + seed) * 2.0F, 0.0F, 1.0F);
        body.y += sob * 0.25F;
        head.xRot += sob * 0.06F;
        rightArm.zRot += sob * 0.03F;
        leftArm.zRot -= sob * 0.03F;
        float wipe = Mth.clamp(Mth.sin(ageInTicks * 0.025F + seed) * 3.0F - 2.0F, 0.0F, 1.0F) * (1.0F - amount);
        Anim.blendRotation(rightArm, -1.25F, 0.35F, 0.1F, wipe);
        Anim.blendX(rightForearm, -1.55F, wipe);
        head.xRot += wipe * 0.15F;

        float alert = entity.alert(partial);
        if (alert > 0.0F) {
            float shake = Mth.sin(ageInTicks * 3.1F) * 0.05F * alert;
            float rock = Mth.sin(ageInTicks * 0.45F) * 0.06F * alert;
            Anim.blendRotation(rightArm, -2.35F, 0.0F, 0.6F, alert);
            Anim.blendRotation(leftArm, -2.35F, 0.0F, -0.6F, alert);
            Anim.blendX(rightForearm, -1.35F, alert);
            Anim.blendX(leftForearm, -1.35F, alert);
            Anim.blendRotation(head, 0.55F + rock, yaw * (1.0F - alert) + shake * 2.0F, shake, alert);
            body.xRot = Mth.lerp(alert, body.xRot, 0.3F + rock);
            body.zRot += shake;
            rightLeg.xRot = Mth.lerp(alert, rightLeg.xRot, -0.15F);
            leftLeg.xRot = Mth.lerp(alert, leftLeg.xRot, 0.1F);
            rightLeg.zRot = 0.06F * alert;
            leftLeg.zRot = -0.06F * alert;
        }

        float scream = entity.scream(partial);
        if (scream > 0.0F) {
            float time = Math.max(0.0F, Anim.elapsed(entity.screamAnimation, ageInTicks));
            float inhale = Anim.window(time, 0.0F, 0.18F) * (1.0F - Anim.window(time, 0.18F, 0.32F));
            float burst = Anim.window(time, 0.15F, 0.38F) * (1.0F - Anim.window(time, 2.3F, 2.8F) * 0.55F);
            float tremble = Mth.sin(ageInTicks * 4.3F) * 0.06F * burst;
            float gasp = Mth.sin(ageInTicks * 0.8F) * 0.08F * burst;

            float headX = 0.2F * inhale - 0.55F * burst + tremble;
            Anim.blendRotation(head, headX, tremble * 0.6F, tremble, scream);
            skull.xRot = (-0.12F * inhale - 0.75F * burst - gasp - tremble * 0.5F) * scream;
            body.xRot = Mth.lerp(scream, body.xRot, 0.12F * inhale - 0.28F * burst);
            body.y -= 0.6F * inhale * scream;

            float out = burst;
            Anim.blendRotation(rightArm, Mth.lerp(out, -2.35F, -0.35F), 0.0F, Mth.lerp(out, 0.6F, 1.15F) + tremble, scream);
            Anim.blendRotation(leftArm, Mth.lerp(out, -2.35F, -0.35F), 0.0F, Mth.lerp(out, -0.6F, -1.15F) - tremble, scream);
            Anim.blendX(rightForearm, Mth.lerp(out, -1.35F, -0.6F) + tremble, scream);
            Anim.blendX(leftForearm, Mth.lerp(out, -1.35F, -0.6F) - tremble, scream);
            rightLeg.zRot = Mth.lerp(scream, rightLeg.zRot, 0.12F * burst);
            leftLeg.zRot = Mth.lerp(scream, leftLeg.zRot, -0.12F * burst);
        }

        float settle = Math.max(0.0F, Math.min(scream, 1.0F - alert)) * (entity.getState() == Screamer.STATE_IDLE ? 1.0F : 0.0F);
        if (settle > 0.0F) {
            head.xRot = Mth.lerp(settle, head.xRot, 0.75F);
            Anim.blendX(rightForearm, -0.9F, settle);
            Anim.blendX(leftForearm, -0.9F, settle);
        }

        float sway = Mth.sin(ageInTicks * 0.06F + seed) * 0.05F;
        float lean = skull.xRot + head.xRot + body.xRot;
        backHair.xRot = -lean * 0.85F + amount * 0.18F + sway;
        rightLock.xRot = -lean * 0.9F + sway + Math.abs(swing) * 0.1F * amount;
        leftLock.xRot = -lean * 0.9F - sway;
        rightLock.zRot = 0.05F - head.zRot * 0.8F;
        leftLock.zRot = -0.05F - head.zRot * 0.8F;
    }
}
