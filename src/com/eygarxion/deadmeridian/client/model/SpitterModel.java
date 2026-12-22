package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Spitter;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class SpitterModel extends HierarchicalModel<Spitter> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("spitter"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart torso;
    private final ModelPart neck;
    private final ModelPart sac;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;

    public SpitterModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        torso = hips.getChild("torso");
        neck = torso.getChild("neck");
        sac = neck.getChild("sac");
        head = neck.getChild("head");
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
                .texOffs(56, 0).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 6.0F, 3.0F), PartPose.offset(-2.0F, -12.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(94, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(88, 12).addBox(-1.5F, 5.0F, -2.5F, 3.0F, 1.0F, 4.0F), PartPose.offset(0.0F, 6.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(56, 0).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 6.0F, 3.0F), PartPose.offset(2.0F, -12.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(94, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(88, 12).mirror().addBox(-1.5F, 5.0F, -2.5F, 3.0F, 1.0F, 4.0F), PartPose.offset(0.0F, 6.0F, 0.0F));

        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(0, 12).addBox(-3.5F, -3.0F, -2.0F, 7.0F, 3.0F, 4.0F), PartPose.offset(0.0F, -12.0F, 0.0F));

        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(42, 12).addBox(-3.0F, -4.0F, -1.5F, 6.0F, 4.0F, 3.0F)
                .texOffs(26, 0).addBox(-4.0F, -10.0F, -2.5F, 8.0F, 6.0F, 5.0F)
                .texOffs(0, 19).addBox(-3.5F, -8.5F, -3.0F, 3.0F, 4.0F, 1.0F)
                .texOffs(8, 19).addBox(0.5F, -8.5F, -3.0F, 3.0F, 4.0F, 1.0F)
                .texOffs(52, 0).addBox(-0.5F, -10.0F, 2.5F, 1.0F, 9.0F, 1.0F)
                .texOffs(58, 19).addBox(-2.5F, -9.0F, 2.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(46, 19).addBox(1.5F, -7.0F, 2.5F, 2.0F, 2.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.38F, 0.0F, 0.0F));

        PartDefinition neck = torso.addOrReplaceChild("neck", CubeListBuilder.create()
                .texOffs(60, 12).addBox(-1.5F, -4.0F, -1.5F, 3.0F, 4.0F, 3.0F), PartPose.offsetAndRotation(0.0F, -10.0F, -0.5F, -0.3F, 0.0F, 0.0F));
        neck.addOrReplaceChild("sac", CubeListBuilder.create()
                .texOffs(76, 0).addBox(-2.5F, -2.0F, -3.5F, 5.0F, 4.0F, 4.0F)
                .texOffs(16, 19).addBox(-1.5F, 2.0F, -3.0F, 3.0F, 1.0F, 3.0F), PartPose.offset(0.0F, -1.5F, -1.0F));

        PartDefinition head = neck.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-3.0F, -6.0F, -5.0F, 6.0F, 5.0F, 7.0F)
                .texOffs(28, 19).addBox(-3.5F, -5.0F, -5.5F, 7.0F, 1.0F, 2.0F)
                .texOffs(70, 19).addBox(-2.5F, -1.0F, -5.0F, 5.0F, 1.0F, 1.0F)
                .texOffs(72, 12).addBox(-2.0F, -7.0F, -3.0F, 4.0F, 1.0F, 4.0F), PartPose.offset(0.0F, -4.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(22, 12).addBox(-2.5F, 0.0F, -5.0F, 5.0F, 2.0F, 5.0F)
                .texOffs(82, 19).addBox(-2.0F, -1.0F, -4.8F, 4.0F, 1.0F, 1.0F)
                .texOffs(52, 19).addBox(-1.0F, 2.0F, -4.5F, 2.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -1.0F, 1.5F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(68, 0).addBox(-2.0F, -1.0F, -1.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(102, 12).addBox(-2.5F, -1.5F, -1.5F, 3.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(-4.0F, -9.0F, 0.0F, 0.0F, 0.0F, 0.12F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(102, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(114, 12).addBox(-1.5F, 6.0F, -1.5F, 3.0F, 2.0F, 3.0F)
                .texOffs(62, 19).addBox(-1.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(66, 19).addBox(0.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F), PartPose.offsetAndRotation(-1.0F, 6.0F, 0.0F, -0.25F, 0.0F, 0.0F));
        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(68, 0).mirror().addBox(0.0F, -1.0F, -1.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(102, 12).mirror().addBox(-0.5F, -1.5F, -1.5F, 3.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(4.0F, -9.0F, 0.0F, 0.0F, 0.0F, -0.12F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(102, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(114, 12).mirror().addBox(-1.5F, 6.0F, -1.5F, 3.0F, 2.0F, 3.0F)
                .texOffs(62, 19).mirror().addBox(-1.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F)
                .texOffs(66, 19).mirror().addBox(0.5F, 8.0F, -1.5F, 1.0F, 2.0F, 1.0F), PartPose.offsetAndRotation(1.0F, 6.0F, 0.0F, -0.25F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Spitter entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.9F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;
        float seed = Anim.seed(entity);

        gait.legs(rightLeg, leftLeg);
        rightShin.xRot = Math.max(0.0F, -swing) * 0.7F * amount + 0.12F;
        leftShin.xRot = Math.max(0.0F, swing) * 0.7F * amount + 0.12F;
        rightLeg.xRot -= 0.1F;
        leftLeg.xRot -= 0.1F;
        hips.y += gait.bob() * 0.8F;
        hips.zRot = swing * 0.06F * amount;
        torso.zRot = -swing * 0.08F * amount + Mth.sin(ageInTicks * 0.07F + seed) * 0.03F;
        torso.xRot += Mth.sin(ageInTicks * 0.1F + seed) * 0.03F;

        head.yRot = yaw * 0.8F;
        neck.yRot = yaw * 0.2F;
        head.xRot = headPitch * Mth.DEG_TO_RAD - 0.1F;
        head.zRot = Mth.sin(ageInTicks * 0.06F + seed) * 0.12F;
        jaw.xRot = 0.18F + Mth.sin(ageInTicks * 0.13F + seed) * 0.06F;

        float pulse = Mth.sin(ageInTicks * 0.2F + seed) * 0.05F;
        float swell = entity.swell(ageInTicks - entity.tickCount);
        float spit = entity.spit(ageInTicks - entity.tickCount);
        float held = spit > 0.0F ? Math.max(0.0F, 1.0F - spit * 3.0F) : 0.0F;
        swell = Math.max(swell, held);
        float grow = 1.0F + pulse + swell * 0.7F;
        sac.xScale = grow;
        sac.yScale = 1.0F + pulse * 0.6F + swell * 0.5F;
        sac.zScale = grow + swell * 0.2F;

        gait.arms(rightArm, leftArm, 0.25F);
        rightArm.zRot += Mth.sin(ageInTicks * 0.08F + seed) * 0.05F + swing * 0.1F * amount;
        leftArm.zRot -= Mth.sin(ageInTicks * 0.08F + seed + 1.3F) * 0.05F - swing * 0.1F * amount;
        rightForearm.xRot -= 0.2F + Math.max(0.0F, swing) * 0.3F * amount;
        leftForearm.xRot -= 0.2F + Math.max(0.0F, -swing) * 0.3F * amount;

        if (swell > 0.0F) {
            torso.xRot -= swell * 0.35F;
            neck.xRot -= swell * 0.45F;
            head.xRot -= swell * 0.5F;
            jaw.xRot += swell * 0.25F;
            head.zRot *= 1.0F - swell;
            rightArm.zRot += swell * 0.35F;
            leftArm.zRot -= swell * 0.35F;
            rightArm.xRot -= swell * 0.3F;
            leftArm.xRot -= swell * 0.3F;
            torso.x += Mth.sin(ageInTicks * 2.1F) * swell * 0.15F * (1.0F - held);
        }
        if (spit > 0.0F) {
            float lunge = Mth.sin(Anim.smooth(Math.min(1.0F, spit * 1.6F)) * Mth.PI);
            torso.xRot += lunge * 0.55F;
            neck.xRot += lunge * 0.5F;
            head.xRot += lunge * 0.35F;
            jaw.xRot += lunge * 0.95F;
            rightArm.xRot += lunge * 0.4F;
            leftArm.xRot += lunge * 0.4F;
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot -= strike * 1.4F;
            rightForearm.xRot -= strike * 0.4F;
            torso.yRot -= strike * 0.2F;
        }
    }
}
