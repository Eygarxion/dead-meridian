package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.BroodMother;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class BroodMotherModel extends HierarchicalModel<BroodMother> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("brood_mother"), "main");

    private final ModelPart root;
    private final ModelPart belly;
    private final ModelPart sacs;
    private final ModelPart chest;
    private final ModelPart head;
    private final ModelPart hair;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;
    private final ModelPart rightStub;
    private final ModelPart leftStub;
    private final ModelPart[] sac = new ModelPart[7];

    public BroodMotherModel(ModelPart model) {
        root = model.getChild("root");
        belly = root.getChild("belly");
        sacs = belly.getChild("sacs");
        for (int i = 0; i < sac.length; i++) {
            sac[i] = sacs.getChild("sac" + i);
        }
        chest = belly.getChild("chest");
        head = chest.getChild("head");
        hair = head.getChild("hair");
        jaw = head.getChild("jaw");
        rightArm = chest.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = chest.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = belly.getChild("right_leg");
        rightShin = rightLeg.getChild("right_shin");
        leftLeg = belly.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
        rightStub = chest.getChild("right_stub");
        leftStub = chest.getChild("left_stub");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));
        PartDefinition belly = root.addOrReplaceChild("belly", CubeListBuilder.create()
                .texOffs(58, 0).addBox(-7.0F, -6.0F, -7.0F, 14.0F, 11.0F, 12.0F)
                .texOffs(0, 0).addBox(-9.0F, -8.0F, 3.0F, 18.0F, 14.0F, 11.0F)
                .texOffs(86, 25).addBox(-6.0F, -5.0F, 14.0F, 12.0F, 10.0F, 5.0F)
                .texOffs(0, 25).addBox(-6.0F, 5.0F, -3.0F, 12.0F, 3.0F, 14.0F)
                .texOffs(52, 70).addBox(-4.0F, 8.0F, 2.0F, 8.0F, 2.0F, 8.0F)
                .texOffs(60, 42).addBox(9.0F, -4.0F, 5.0F, 3.0F, 7.0F, 7.0F)
                .texOffs(104, 70).addBox(-11.0F, -2.0F, 7.0F, 2.0F, 5.0F, 5.0F)
                .texOffs(0, 70).addBox(-5.0F, -7.5F, -6.0F, 10.0F, 2.0F, 9.0F)
                .texOffs(44, 57).addBox(-7.0F, -9.5F, 3.0F, 14.0F, 2.0F, 10.0F)
                .texOffs(12, 98).addBox(-3.0F, 7.0F, -2.0F, 1.0F, 6.0F, 1.0F)
                .texOffs(116, 98).addBox(4.0F, 9.0F, 6.0F, 1.0F, 4.0F, 1.0F), PartPose.offset(0.0F, -13.0F, 2.0F));
        PartDefinition sacs = belly.addOrReplaceChild("sacs", CubeListBuilder.create(), PartPose.offset(0.0F, -8.0F, 0.0F));
        sacs.addOrReplaceChild("sac0", CubeListBuilder.create()
                .texOffs(0, 42).addBox(-4.0F, -7.0F, -4.0F, 8.0F, 7.0F, 8.0F), PartPose.offset(-3.0F, 0.0F, 6.0F));
        sacs.addOrReplaceChild("sac1", CubeListBuilder.create()
                .texOffs(92, 57).addBox(-3.0F, -6.0F, -3.0F, 6.0F, 6.0F, 6.0F), PartPose.offset(4.5F, 0.0F, 4.0F));
        sacs.addOrReplaceChild("sac2", CubeListBuilder.create()
                .texOffs(84, 70).addBox(-2.5F, -5.0F, -2.5F, 5.0F, 5.0F, 5.0F), PartPose.offset(-3.5F, 2.0F, -3.0F));
        sacs.addOrReplaceChild("sac3", CubeListBuilder.create()
                .texOffs(0, 57).addBox(-3.5F, -6.0F, -3.5F, 7.0F, 6.0F, 7.0F), PartPose.offset(2.5F, 0.0F, 11.0F));
        sacs.addOrReplaceChild("sac4", CubeListBuilder.create()
                .texOffs(46, 90).addBox(-2.0F, -4.0F, -2.0F, 4.0F, 4.0F, 4.0F), PartPose.offset(3.0F, 2.0F, -2.0F));
        sacs.addOrReplaceChild("sac5", CubeListBuilder.create()
                .texOffs(46, 98).addBox(-1.5F, -3.0F, -1.5F, 3.0F, 3.0F, 3.0F), PartPose.offset(7.0F, 0.0F, 13.5F));
        sacs.addOrReplaceChild("sac6", CubeListBuilder.create()
                .texOffs(0, 81).addBox(-2.5F, -4.0F, -2.5F, 5.0F, 4.0F, 5.0F), PartPose.offset(10.5F, 4.0F, 8.5F));
        sacs.addOrReplaceChild("husk", CubeListBuilder.create()
                .texOffs(0, 90).addBox(-3.0F, -2.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(80, 98).addBox(-2.0F, -2.5F, -2.0F, 4.0F, 1.0F, 4.0F), PartPose.offset(-5.0F, 0.0F, 13.0F));
        PartDefinition chest = belly.addOrReplaceChild("chest", CubeListBuilder.create()
                .texOffs(52, 25).addBox(-5.0F, -10.0F, -4.0F, 10.0F, 10.0F, 7.0F)
                .texOffs(48, 81).addBox(-7.0F, -11.0F, -3.0F, 14.0F, 3.0F, 5.0F)
                .texOffs(24, 90).addBox(-5.0F, -9.0F, -5.0F, 10.0F, 7.0F, 1.0F)
                .texOffs(10, 105).addBox(-1.0F, -10.0F, 3.0F, 2.0F, 2.0F, 1.0F)
                .texOffs(16, 105).addBox(-1.0F, -7.0F, 3.0F, 2.0F, 2.0F, 1.0F)
                .texOffs(22, 105).addBox(-1.0F, -4.0F, 3.0F, 2.0F, 2.0F, 1.0F)
                .texOffs(84, 90).addBox(-4.0F, -12.0F, -1.0F, 8.0F, 2.0F, 5.0F)
                .texOffs(0, 98).addBox(-1.5F, -14.0F, -4.0F, 3.0F, 4.0F, 3.0F), PartPose.offsetAndRotation(0.0F, 1.0F, -7.0F, 0.75F, 0.0F, 0.0F));
        PartDefinition head = chest.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(32, 42).addBox(-3.5F, -7.0F, -6.0F, 7.0F, 7.0F, 7.0F)
                .texOffs(70, 98).addBox(-5.0F, -6.0F, -3.0F, 2.0F, 3.0F, 3.0F), PartPose.offsetAndRotation(0.0F, -13.0F, -3.5F, -0.55F, 0.0F, 0.0F));
        head.addOrReplaceChild("hair", CubeListBuilder.create()
                .texOffs(38, 70).addBox(-3.5F, 0.0F, 0.0F, 7.0F, 11.0F, 0.0F)
                .texOffs(92, 42).addBox(3.6F, 0.0F, -5.0F, 0.0F, 9.0F, 5.0F), PartPose.offsetAndRotation(0.0F, -6.5F, 1.2F, 0.2F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(86, 81).addBox(-3.5F, 0.0F, -6.0F, 7.0F, 2.0F, 6.0F)
                .texOffs(32, 98).addBox(-1.5F, -0.5F, -5.0F, 3.0F, 2.0F, 4.0F), PartPose.offset(0.0F, -1.0F, -0.5F));
        PartDefinition rightArm = chest.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(80, 42).addBox(-1.5F, -1.0F, -1.5F, 3.0F, 11.0F, 3.0F), PartPose.offsetAndRotation(-8.0F, -9.0F, -1.5F, -1.7F, 0.0F, 0.6F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(116, 57).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 9.0F, 3.0F)
                .texOffs(16, 98).addBox(-2.0F, 9.0F, -3.0F, 4.0F, 2.0F, 4.0F)
                .texOffs(96, 98).addBox(-2.0F, 10.0F, -7.0F, 1.0F, 1.0F, 4.0F)
                .texOffs(58, 98).addBox(-0.5F, 10.0F, -8.0F, 1.0F, 1.0F, 5.0F)
                .texOffs(106, 98).addBox(1.0F, 10.0F, -7.0F, 1.0F, 1.0F, 4.0F), PartPose.offsetAndRotation(0.0F, 10.0F, 0.0F, 0.9F, 0.0F, 0.0F));
        chest.addOrReplaceChild("right_stub", CubeListBuilder.create()
                .texOffs(76, 90).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(0, 105).addBox(-1.0F, 6.0F, -2.5F, 2.0F, 1.0F, 3.0F), PartPose.offsetAndRotation(-3.0F, -3.0F, -4.5F, -1.2F, 0.0F, 0.2F));
        PartDefinition leftArm = chest.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(80, 42).mirror().addBox(-1.5F, -1.0F, -1.5F, 3.0F, 11.0F, 3.0F)
                .texOffs(62, 90).addBox(0.5F, 3.0F, -2.5F, 3.0F, 4.0F, 4.0F), PartPose.offsetAndRotation(8.0F, -9.0F, -1.5F, -1.7F, 0.0F, -0.6F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(116, 57).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 9.0F, 3.0F)
                .texOffs(16, 98).mirror().addBox(-2.0F, 9.0F, -3.0F, 4.0F, 2.0F, 4.0F)
                .texOffs(96, 98).mirror().addBox(-2.0F, 10.0F, -7.0F, 1.0F, 1.0F, 4.0F)
                .texOffs(58, 98).mirror().addBox(-0.5F, 10.0F, -8.0F, 1.0F, 1.0F, 5.0F)
                .texOffs(106, 98).mirror().addBox(1.0F, 10.0F, -7.0F, 1.0F, 1.0F, 4.0F)
                .texOffs(20, 81).addBox(-2.0F, 2.0F, -2.0F, 4.0F, 5.0F, 4.0F), PartPose.offsetAndRotation(0.0F, 10.0F, 0.0F, 0.9F, 0.0F, 0.0F));
        chest.addOrReplaceChild("left_stub", CubeListBuilder.create()
                .texOffs(76, 90).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 6.0F, 2.0F)
                .texOffs(0, 105).mirror().addBox(-1.0F, 6.0F, -2.5F, 2.0F, 1.0F, 3.0F), PartPose.offsetAndRotation(3.0F, -3.0F, -4.5F, -1.2F, 0.0F, -0.2F));
        PartDefinition rightLeg = belly.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(28, 57).addBox(-2.0F, -1.0F, -2.0F, 4.0F, 9.0F, 4.0F), PartPose.offsetAndRotation(-9.0F, -1.0F, 9.0F, -0.5F, 0.0F, 0.45F));
        rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(36, 81).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 6.0F, 3.0F)
                .texOffs(110, 90).addBox(-2.0F, 6.0F, -3.5F, 4.0F, 2.0F, 5.0F), PartPose.offsetAndRotation(0.0F, 8.0F, 0.0F, 0.5F, 0.0F, -0.45F));
        PartDefinition leftLeg = belly.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(28, 57).mirror().addBox(-2.0F, -1.0F, -2.0F, 4.0F, 9.0F, 4.0F), PartPose.offsetAndRotation(9.0F, -1.0F, 9.0F, -0.5F, 0.0F, -0.45F));
        leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(36, 81).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 6.0F, 3.0F)
                .texOffs(110, 90).mirror().addBox(-2.0F, 6.0F, -3.5F, 4.0F, 2.0F, 5.0F), PartPose.offsetAndRotation(0.0F, 8.0F, 0.0F, 0.5F, 0.0F, 0.45F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(BroodMother entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.4F);
        float amount = gait.speed();
        float swing = Mth.sin(gait.step());
        float seed = Anim.seed(entity);
        float partial = ageInTicks - entity.tickCount;
        float breath = Mth.sin(ageInTicks * 0.07F + seed);

        belly.y += breath * 0.4F + Math.abs(swing) * 0.9F * amount;
        belly.zRot = swing * 0.07F * amount;
        belly.yRot = swing * 0.05F * amount;
        chest.yRot = -swing * 0.16F * amount;
        chest.xRot += breath * 0.04F - Math.abs(swing) * 0.08F * amount;
        rightArm.xRot += swing * 0.4F * amount;
        leftArm.xRot -= swing * 0.4F * amount;
        rightForearm.xRot -= Math.max(0.0F, swing) * 0.5F * amount;
        leftForearm.xRot -= Math.max(0.0F, -swing) * 0.5F * amount;
        rightLeg.xRot -= swing * 0.35F * amount;
        leftLeg.xRot += swing * 0.35F * amount;
        rightShin.xRot += Math.max(0.0F, swing) * 0.3F * amount;
        leftShin.xRot += Math.max(0.0F, -swing) * 0.3F * amount;
        head.yRot = netHeadYaw * Mth.DEG_TO_RAD * 0.7F;
        head.xRot += headPitch * Mth.DEG_TO_RAD * 0.5F;
        head.zRot = Mth.sin(ageInTicks * 0.035F + seed) * 0.22F + 0.12F;
        hair.xRot += amount * 0.3F + Mth.sin(ageInTicks * 0.09F + seed) * 0.05F;
        jaw.xRot = 0.12F + Mth.sin(ageInTicks * 0.11F + seed) * 0.08F;
        float spasm = Math.max(0.0F, Mth.sin(ageInTicks * 0.05F + seed)) * Mth.sin(ageInTicks * 1.1F + seed);
        rightStub.xRot += spasm * 0.3F + breath * 0.05F;
        leftStub.xRot -= spasm * 0.22F - breath * 0.05F;
        rightStub.zRot += spasm * 0.1F;
        for (int i = 0; i < sac.length; i++) {
            float pulse = 1.0F + Mth.sin(ageInTicks * 0.13F + i * 1.7F + seed) * 0.07F;
            sac[i].xScale = pulse;
            sac[i].yScale = pulse + Math.abs(swing) * 0.04F * amount;
            sac[i].zScale = pulse;
            sac[i].zRot = swing * 0.06F * amount * (i % 2 == 0 ? 1.0F : -1.0F);
        }

        float birth = entity.blend(BroodMother.ACTION_BIRTH, partial);
        if (birth > 0.0F) {
            float t = entity.getAction() == BroodMother.ACTION_BIRTH ? entity.actionProgress(partial) : 1.0F;
            float b = Mth.sin(Math.min(1.0F, t * 1.6F) * Mth.PI * 0.5F) * birth;
            float quake = Mth.sin(ageInTicks * 2.2F) * b;
            chest.xRot -= 0.55F * b;
            head.xRot -= 0.5F * b;
            jaw.xRot += 0.9F * b;
            belly.zRot += quake * 0.06F;
            belly.y += 1.5F * b;
            rightArm.zRot += 0.35F * b;
            leftArm.zRot -= 0.35F * b;
            rightStub.xRot -= 0.6F * b + quake * 0.3F;
            leftStub.xRot -= 0.6F * b - quake * 0.3F;
            for (int i = 0; i < sac.length; i++) {
                float grow = t > 0.6F ? 1.0F - 0.4F * birth : 1.0F + 0.45F * b + Mth.sin(ageInTicks * 1.4F + i) * 0.1F * b;
                sac[i].xScale = grow;
                sac[i].yScale = grow;
                sac[i].zScale = grow;
            }
        }

        float spit = entity.blend(BroodMother.ACTION_SPIT, partial);
        if (spit > 0.0F) {
            float t = entity.getAction() == BroodMother.ACTION_SPIT ? entity.actionProgress(partial) : 1.0F;
            float draw = Anim.window(t, 0.0F, 0.45F) * (1.0F - Anim.window(t, 0.5F, 0.62F)) * spit;
            float heave = Anim.window(t, 0.5F, 0.62F) * (1.0F - Anim.window(t, 0.75F, 1.0F)) * spit;
            chest.xRot += -0.45F * draw + 0.35F * heave;
            head.xRot += -0.5F * draw + 0.3F * heave;
            head.z -= 2.0F * heave;
            jaw.xRot += 0.5F * draw + 1.1F * heave;
            belly.y += 1.0F * draw;
        }

        float slam = entity.blend(BroodMother.ACTION_SLAM, partial);
        if (slam > 0.0F) {
            float t = entity.getAction() == BroodMother.ACTION_SLAM ? entity.actionProgress(partial) : 1.0F;
            float up = (t < 0.5F ? Anim.smooth(t * 2.0F) : 1.0F - Anim.smooth((t - 0.5F) * 2.0F)) * slam;
            chest.xRot -= 0.6F * up;
            Anim.blendRotation(rightArm, -3.0F, 0.0F, 0.35F, up);
            Anim.blendRotation(leftArm, -3.0F, 0.0F, -0.35F, up);
            Anim.blendX(rightForearm, 0.3F, up);
            Anim.blendX(leftForearm, 0.3F, up);
            jaw.xRot += 0.6F * up;
        }

        float strike = entity.strike(partial);
        if (strike >= 0.0F) {
            boolean right = entity.strikeRight();
            float side = right ? 1.0F : -1.0F;
            ModelPart arm = right ? rightArm : leftArm;
            ModelPart fore = right ? rightForearm : leftForearm;
            float raise = Anim.window(strike, 0.0F, 0.2F);
            float slash = Anim.window(strike, 0.2F, 0.42F);
            float settle = Anim.window(strike, 0.55F, 1.0F);
            float up = raise * (1.0F - slash);
            float through = slash * (1.0F - settle);
            Anim.blendRotation(arm, -2.8F, 0.0F, side * 0.7F, up);
            Anim.blendRotation(arm, -1.3F, 0.0F, -side * 0.2F, through);
            Anim.blendX(fore, 0.2F, up);
            Anim.blendX(fore, 1.0F, through);
            chest.yRot += side * (-0.25F * up + 0.4F * through);
            jaw.xRot += 0.5F * (up + through);
        }
    }
}
