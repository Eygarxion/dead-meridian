package com.helcar.kiyamet.client.model;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.entity.Snare;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;

public class SnareModel extends HierarchicalModel<Snare> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(Kiyamet.id("snare"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart torso;
    private final ModelPart neck;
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
    private final ModelPart strands;

    public SnareModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        torso = hips.getChild("torso");
        strands = torso.getChild("strands");
        neck = torso.getChild("neck");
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
                .texOffs(36, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(88, 13).addBox(-1.5F, 8.0F, -1.5F, 3.0F, 2.0F, 3.0F), PartPose.offset(-2.0F, -20.0F, 0.0F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(44, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(24, 21).addBox(-1.0F, 9.0F, -3.0F, 2.0F, 1.0F, 3.0F), PartPose.offset(0.0F, 10.0F, 0.0F));
        PartDefinition leftLeg = root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(36, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(88, 13).mirror().addBox(-1.5F, 8.0F, -1.5F, 3.0F, 2.0F, 3.0F), PartPose.offset(2.0F, -20.0F, 0.0F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(44, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 10.0F, 2.0F)
                .texOffs(24, 21).mirror().addBox(-1.0F, 9.0F, -3.0F, 2.0F, 1.0F, 3.0F), PartPose.offset(0.0F, 10.0F, 0.0F));

        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(8, 13).addBox(-3.5F, -3.0F, -2.0F, 7.0F, 3.0F, 4.0F)
                .texOffs(80, 0).addBox(-4.0F, -1.0F, -2.5F, 8.0F, 4.0F, 5.0F), PartPose.offset(0.0F, -20.0F, 0.0F));

        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(106, 0).addBox(-2.5F, -5.0F, -1.5F, 5.0F, 5.0F, 3.0F)
                .texOffs(56, 0).addBox(-4.0F, -12.0F, -2.0F, 8.0F, 7.0F, 4.0F)
                .texOffs(62, 13).addBox(-1.5F, -11.0F, -2.6F, 3.0F, 6.0F, 1.0F)
                .texOffs(52, 0).addBox(-0.5F, -12.0F, 2.0F, 1.0F, 11.0F, 1.0F)
                .texOffs(30, 13).addBox(-4.5F, -12.5F, -2.5F, 3.0F, 2.0F, 5.0F)
                .texOffs(46, 13).addBox(1.5F, -12.5F, -2.5F, 3.0F, 2.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -3.0F, 0.0F, 0.18F, 0.0F, 0.0F));
        torso.addOrReplaceChild("strands", CubeListBuilder.create()
                .texOffs(84, 13).addBox(-1.0F, 0.0F, 0.0F, 2.0F, 6.0F, 0.0F)
                .texOffs(42, 21).addBox(-2.5F, 0.0F, 0.0F, 1.0F, 4.0F, 0.0F)
                .texOffs(116, 13).addBox(1.5F, 0.0F, 0.0F, 1.0F, 5.0F, 0.0F), PartPose.offset(0.0F, -5.0F, -2.7F));

        PartDefinition neck = torso.addOrReplaceChild("neck", CubeListBuilder.create()
                .texOffs(0, 13).addBox(-1.0F, -6.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(100, 13).addBox(-1.5F, -3.0F, -1.5F, 3.0F, 2.0F, 3.0F), PartPose.offsetAndRotation(0.0F, -12.0F, 0.0F, 0.35F, 0.0F, 0.0F));
        PartDefinition head = neck.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(16, 0).addBox(-2.5F, -7.0F, -3.0F, 5.0F, 7.0F, 5.0F)
                .texOffs(44, 21).addBox(-3.0F, -6.0F, -3.5F, 6.0F, 2.0F, 1.0F)
                .texOffs(0, 21).addBox(-1.5F, -8.0F, -2.0F, 3.0F, 1.0F, 3.0F), PartPose.offsetAndRotation(0.0F, -6.0F, 0.0F, -0.45F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(70, 13).addBox(-2.0F, 0.0F, -3.0F, 4.0F, 3.0F, 3.0F)
                .texOffs(58, 21).addBox(-1.0F, 3.0F, -2.5F, 2.0F, 3.0F, 0.0F), PartPose.offset(0.0F, -1.0F, 0.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-1.5F, -1.0F, -1.0F, 2.0F, 11.0F, 2.0F), PartPose.offsetAndRotation(-4.5F, -11.5F, 0.0F, 0.0F, 0.0F, 0.1F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(8, 0).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 11.0F, 2.0F)
                .texOffs(12, 21).addBox(-1.5F, 11.0F, -1.5F, 3.0F, 1.0F, 3.0F)
                .texOffs(34, 21).addBox(-1.5F, 12.0F, -1.5F, 1.0F, 3.0F, 1.0F)
                .texOffs(112, 13).addBox(0.5F, 12.0F, -1.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(38, 21).addBox(-0.5F, 12.0F, 0.5F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(-0.5F, 10.0F, 0.0F, -0.15F, 0.0F, 0.0F));
        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(0, 0).mirror().addBox(-0.5F, -1.0F, -1.0F, 2.0F, 11.0F, 2.0F), PartPose.offsetAndRotation(4.5F, -11.5F, 0.0F, 0.0F, 0.0F, -0.1F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(8, 0).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 11.0F, 2.0F)
                .texOffs(12, 21).mirror().addBox(-1.5F, 11.0F, -1.5F, 3.0F, 1.0F, 3.0F)
                .texOffs(34, 21).mirror().addBox(-1.5F, 12.0F, -1.5F, 1.0F, 3.0F, 1.0F)
                .texOffs(112, 13).mirror().addBox(0.5F, 12.0F, -1.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(38, 21).mirror().addBox(-0.5F, 12.0F, 0.5F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.5F, 10.0F, 0.0F, -0.15F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 128, 64);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Snare entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.7F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;

        gait.legs(rightLeg, leftLeg);
        rightShin.xRot = Math.max(0.0F, -swing) * 0.9F * amount + 0.08F;
        leftShin.xRot = Math.max(0.0F, swing) * 0.9F * amount + 0.08F;
        hips.y += gait.bob() * 1.2F;
        hips.zRot = swing * 0.05F * amount;
        torso.zRot = -swing * 0.1F * amount + Mth.sin(ageInTicks * 0.05F + seed) * 0.05F;
        torso.xRot += Mth.sin(ageInTicks * 0.08F + seed) * 0.04F;

        neck.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.4F;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.6F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.8F;
        head.zRot = Mth.sin(ageInTicks * 0.04F + seed) * 0.25F + 0.15F;
        jaw.xRot = 0.25F + Mth.sin(ageInTicks * 0.11F + seed) * 0.1F;
        strands.xRot = Mth.sin(ageInTicks * 0.09F + seed) * 0.12F + amount * swing * 0.2F;
        strands.zRot = Mth.cos(ageInTicks * 0.07F + seed) * 0.08F;

        rightArm.xRot = -swing * 0.5F * amount + Mth.sin(ageInTicks * 0.06F + seed) * 0.05F;
        leftArm.xRot = swing * 0.5F * amount + Mth.sin(ageInTicks * 0.06F + seed + 2.0F) * 0.05F;
        rightArm.zRot += Mth.sin(ageInTicks * 0.05F + seed) * 0.04F;
        leftArm.zRot -= Mth.sin(ageInTicks * 0.05F + seed + 1.0F) * 0.04F;
        rightForearm.xRot -= 0.15F + Math.max(0.0F, swing) * 0.3F * amount;
        leftForearm.xRot -= 0.15F + Math.max(0.0F, -swing) * 0.3F * amount;

        float aim = entity.aim(partial);
        float pull = entity.pull(partial);
        float climb = entity.climbing() ? 1.0F : 0.0F;
        if (climb > 0.0F) {
            float reach = Mth.sin(ageInTicks * 0.5F);
            rightArm.xRot = -2.6F + reach * 0.4F;
            leftArm.xRot = -2.6F - reach * 0.4F;
            rightForearm.xRot = -0.3F;
            leftForearm.xRot = -0.3F;
            rightLeg.xRot = -0.5F - reach * 0.4F;
            leftLeg.xRot = -0.5F + reach * 0.4F;
            torso.xRot -= 0.2F;
        }
        if (aim > 0.0F) {
            torso.xRot -= aim * 0.35F;
            neck.xRot -= aim * 0.5F;
            head.xRot += aim * 0.25F;
            head.zRot *= 1.0F - aim;
            jaw.xRot += aim * 0.9F;
            rightArm.zRot += aim * 0.6F;
            leftArm.zRot -= aim * 0.6F;
            rightArm.xRot -= aim * 0.3F;
            leftArm.xRot -= aim * 0.3F;
            torso.x += Mth.sin(ageInTicks * 1.7F) * aim * 0.2F;
        }
        if (pull > 0.0F) {
            float heave = Mth.sin(ageInTicks * 0.9F) * 0.5F + 0.5F;
            torso.xRot -= 0.3F * pull + heave * 0.2F * pull;
            jaw.xRot += 0.9F * pull;
            rightArm.xRot = -1.1F - heave * 0.6F;
            leftArm.xRot = -1.1F - (1.0F - heave) * 0.6F;
            rightForearm.xRot = -1.2F;
            leftForearm.xRot = -1.2F;
            rightLeg.xRot -= 0.35F * pull;
            leftLeg.xRot += 0.25F * pull;
        }
    }
}
