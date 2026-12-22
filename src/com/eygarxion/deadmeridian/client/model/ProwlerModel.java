package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Prowler;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class ProwlerModel extends HierarchicalModel<Prowler> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(DeadMeridian.id("prowler"), "main");

    private final ModelPart root;
    private final ModelPart hips;
    private final ModelPart torso;
    private final ModelPart head;
    private final ModelPart jaw;
    private final ModelPart rightArm;
    private final ModelPart rightForearm;
    private final ModelPart leftArm;
    private final ModelPart leftForearm;
    private final ModelPart rightLeg;
    private final ModelPart rightShin;
    private final ModelPart rightFoot;
    private final ModelPart leftLeg;
    private final ModelPart leftShin;
    private final ModelPart leftFoot;

    public ProwlerModel(ModelPart model) {
        root = model.getChild("root");
        hips = root.getChild("hips");
        torso = hips.getChild("torso");
        head = torso.getChild("head");
        jaw = head.getChild("jaw");
        rightArm = torso.getChild("right_arm");
        rightForearm = rightArm.getChild("right_forearm");
        leftArm = torso.getChild("left_arm");
        leftForearm = leftArm.getChild("left_forearm");
        rightLeg = hips.getChild("right_leg");
        rightShin = rightLeg.getChild("right_shin");
        rightFoot = rightShin.getChild("right_foot");
        leftLeg = hips.getChild("left_leg");
        leftShin = leftLeg.getChild("left_shin");
        leftFoot = leftShin.getChild("left_foot");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0F, 24.0F, 0.0F));
        PartDefinition hips = root.addOrReplaceChild("hips", CubeListBuilder.create()
                .texOffs(0, 54).addBox(-3.5F, -2.0F, -2.0F, 7.0F, 3.0F, 4.0F), PartPose.offset(0.0F, -13.0F, 0.0F));

        PartDefinition torso = hips.addOrReplaceChild("torso", CubeListBuilder.create()
                .texOffs(0, 17).addBox(-4.0F, -11.0F, -2.5F, 8.0F, 11.0F, 5.0F)
                .texOffs(40, 54).addBox(-3.0F, -4.0F, -3.0F, 6.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -1.0F, 0.0F, 0.45F, 0.0F, 0.0F));

        PartDefinition head = torso.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(26, 17).addBox(-3.5F, -7.0F, -3.5F, 7.0F, 5.0F, 7.0F)
                .texOffs(12, 33).addBox(-3.5F, -8.0F, -4.5F, 7.0F, 1.0F, 9.0F)
                .texOffs(0, 0).addBox(-4.5F, -8.0F, -4.5F, 1.0F, 8.0F, 9.0F)
                .texOffs(20, 0).addBox(3.5F, -8.0F, -4.5F, 1.0F, 8.0F, 9.0F)
                .texOffs(44, 45).addBox(-3.5F, -7.0F, 3.5F, 7.0F, 7.0F, 1.0F)
                .texOffs(20, 61).addBox(-3.5F, -7.0F, -5.0F, 7.0F, 1.0F, 1.0F), PartPose.offsetAndRotation(0.0F, -11.0F, -0.5F, -0.45F, 0.0F, 0.0F));
        head.addOrReplaceChild("jaw", CubeListBuilder.create()
                .texOffs(20, 45).addBox(-3.0F, 0.0F, -6.0F, 6.0F, 2.0F, 6.0F), PartPose.offsetAndRotation(0.0F, -2.0F, 2.5F, 0.05F, 0.0F, 0.0F));

        PartDefinition rightArm = torso.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(0, 33).addBox(-1.5F, -1.0F, -1.5F, 3.0F, 9.0F, 3.0F), PartPose.offsetAndRotation(-5.5F, -10.0F, 0.0F, -0.2F, 0.0F, 0.1F));
        rightArm.addOrReplaceChild("right_forearm", CubeListBuilder.create()
                .texOffs(12, 45).addBox(-1.0F, 0.0F, -1.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(0, 61).addBox(-1.5F, 7.0F, -1.5F, 3.0F, 1.0F, 3.0F)
                .texOffs(12, 61).addBox(-1.5F, 8.0F, -1.5F, 1.0F, 3.0F, 1.0F)
                .texOffs(36, 54).addBox(-0.5F, 8.0F, -1.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(16, 61).addBox(0.5F, 8.0F, -1.5F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.0F, 8.0F, 0.0F, -0.4F, 0.0F, 0.0F));

        PartDefinition leftArm = torso.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(0, 33).mirror().addBox(-1.5F, -1.0F, -1.5F, 3.0F, 9.0F, 3.0F), PartPose.offsetAndRotation(5.5F, -10.0F, 0.0F, -0.2F, 0.0F, -0.1F));
        leftArm.addOrReplaceChild("left_forearm", CubeListBuilder.create()
                .texOffs(12, 45).mirror().addBox(-1.0F, 0.0F, -1.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(0, 61).mirror().addBox(-1.5F, 7.0F, -1.5F, 3.0F, 1.0F, 3.0F)
                .texOffs(12, 61).mirror().addBox(-1.5F, 8.0F, -1.5F, 1.0F, 3.0F, 1.0F)
                .texOffs(36, 54).mirror().addBox(-0.5F, 8.0F, -1.5F, 1.0F, 4.0F, 1.0F)
                .texOffs(16, 61).mirror().addBox(0.5F, 8.0F, -1.5F, 1.0F, 3.0F, 1.0F), PartPose.offsetAndRotation(0.0F, 8.0F, 0.0F, -0.4F, 0.0F, 0.0F));

        PartDefinition rightLeg = hips.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(44, 33).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 7.0F, 3.0F), PartPose.offsetAndRotation(-2.0F, 0.5F, 0.0F, -0.3F, 0.0F, 0.0F));
        PartDefinition rightShin = rightLeg.addOrReplaceChild("right_shin", CubeListBuilder.create()
                .texOffs(0, 45).addBox(-1.5F, 0.0F, -1.5F, 3.0F, 6.0F, 3.0F), PartPose.offsetAndRotation(0.0F, 7.0F, 0.0F, 0.6F, 0.0F, 0.0F));
        rightShin.addOrReplaceChild("right_foot", CubeListBuilder.create()
                .texOffs(22, 54).addBox(-1.5F, 0.0F, -3.0F, 3.0F, 1.0F, 4.0F), PartPose.offsetAndRotation(0.0F, 6.0F, 0.0F, -0.3F, 0.0F, 0.0F));

        PartDefinition leftLeg = hips.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(44, 33).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 7.0F, 3.0F), PartPose.offsetAndRotation(2.0F, 0.5F, 0.0F, -0.3F, 0.0F, 0.0F));
        PartDefinition leftShin = leftLeg.addOrReplaceChild("left_shin", CubeListBuilder.create()
                .texOffs(0, 45).mirror().addBox(-1.5F, 0.0F, -1.5F, 3.0F, 6.0F, 3.0F), PartPose.offsetAndRotation(0.0F, 7.0F, 0.0F, 0.6F, 0.0F, 0.0F));
        leftShin.addOrReplaceChild("left_foot", CubeListBuilder.create()
                .texOffs(22, 54).mirror().addBox(-1.5F, 0.0F, -3.0F, 3.0F, 1.0F, 4.0F), PartPose.offsetAndRotation(0.0F, 6.0F, 0.0F, -0.3F, 0.0F, 0.0F));

        return LayerDefinition.create(mesh, 64, 128);
    }

    @Override
    public ModelPart root() {
        return root;
    }

    @Override
    public void setupAnim(Prowler entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        root.getAllParts().forEach(ModelPart::resetPose);
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 1.1F);
        float amount = gait.speed();
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;

        head.yRot = yaw;
        head.xRot += headPitch * Mth.DEG_TO_RAD - amount * 0.15F;
        gait.head(head, yaw);
        gait.torso(torso);
        torso.xRot += amount * 0.12F;
        hips.y -= Math.abs(Mth.sin(gait.step())) * 0.6F * amount;
        gait.legs(rightLeg, leftLeg);
        rightShin.xRot += Math.max(0.0F, Mth.sin(gait.step())) * 0.6F * amount;
        leftShin.xRot += Math.max(0.0F, -Mth.sin(gait.step())) * 0.6F * amount;
        gait.arms(rightArm, leftArm, 0.1F);
        rightForearm.xRot -= Math.max(0.0F, Mth.sin(gait.step())) * 0.3F * amount;
        leftForearm.xRot -= Math.max(0.0F, -Mth.sin(gait.step())) * 0.3F * amount;
        jaw.xRot += (Mth.sin(ageInTicks * 0.1F) * 0.5F + 0.5F) * 0.08F;

        float shy = Anim.rise(entity.shyAnimation, ageInTicks, 0.3F);
        if (shy > 0.0F) {
            Anim.blendRotation(rightArm, -1.85F, 0.55F, 0.15F, shy);
            Anim.blendX(rightForearm, -1.25F, shy);
            Anim.blendRotation(head, 0.35F, yaw - 0.6F, 0.15F, shy);
            torso.xRot += 0.15F * shy;
        }

        float climb = entity.climb(ageInTicks - entity.tickCount);
        if (climb > 0.0F) {
            float cycle = ageInTicks * 0.6F;
            float reach = Mth.sin(cycle);
            Anim.blendX(torso, 0.05F, climb);
            Anim.blendX(head, -0.65F, climb);
            Anim.blendRotation(rightArm, -2.7F + reach * 0.55F, 0.0F, 0.2F, climb);
            Anim.blendRotation(leftArm, -2.7F - reach * 0.55F, 0.0F, -0.2F, climb);
            Anim.blendX(rightForearm, -0.3F - Math.max(0.0F, reach) * 0.4F, climb);
            Anim.blendX(leftForearm, -0.3F - Math.max(0.0F, -reach) * 0.4F, climb);
            Anim.blendX(rightLeg, -0.9F - reach * 0.5F, climb);
            Anim.blendX(leftLeg, -0.9F + reach * 0.5F, climb);
            Anim.blendX(rightShin, 1.2F, climb);
            Anim.blendX(leftShin, 1.2F, climb);
            hips.z += 1.5F * climb;
        }

        float crouch = Anim.rise(entity.crouchAnimation, ageInTicks, 0.35F);
        if (crouch > 0.0F) {
            float tremble = Mth.sin(ageInTicks * 2.3F) * 0.025F;
            hips.y += 5.5F * crouch;
            Anim.blendX(torso, 1.3F + tremble, crouch);
            Anim.blendRotation(head, -1.2F + headPitch * Mth.DEG_TO_RAD * 0.5F, yaw, 0.0F, crouch);
            Anim.blendRotation(rightArm, -1.15F, 0.0F, 0.3F, crouch);
            Anim.blendRotation(leftArm, -1.15F, 0.0F, -0.3F, crouch);
            Anim.blendX(rightForearm, -0.2F, crouch);
            Anim.blendX(leftForearm, -0.2F, crouch);
            Anim.blendX(rightLeg, -1.35F, crouch);
            Anim.blendX(leftLeg, -1.35F, crouch);
            Anim.blendX(rightShin, 2.0F, crouch);
            Anim.blendX(leftShin, 2.0F, crouch);
            Anim.blendX(rightFoot, -0.65F, crouch);
            Anim.blendX(leftFoot, -0.65F, crouch);
            Anim.blendX(jaw, 0.3F + Mth.sin(ageInTicks * 0.9F) * 0.04F, crouch);
        }

        float leap = Anim.rise(entity.leapAnimation, ageInTicks, 0.15F);
        if (leap > 0.0F) {
            float fall = Mth.clamp((float) (entity.yo - entity.getY()) * 3.0F, 0.0F, 1.0F) * leap;
            Anim.blendX(torso, 0.65F + fall * 0.25F, leap);
            Anim.blendRotation(head, -0.75F - fall * 0.2F, yaw, 0.0F, leap);
            Anim.blendRotation(rightArm, -1.55F - fall * 0.45F, -0.25F, 0.75F - fall * 0.35F, leap);
            Anim.blendRotation(leftArm, -1.55F - fall * 0.45F, 0.25F, -0.75F + fall * 0.35F, leap);
            Anim.blendX(rightForearm, -0.7F + fall * 0.5F, leap);
            Anim.blendX(leftForearm, -0.7F + fall * 0.5F, leap);
            Anim.blendX(rightLeg, 0.85F - fall * 1.2F, leap);
            Anim.blendX(leftLeg, 0.65F - fall * 1.0F, leap);
            Anim.blendX(rightShin, 1.1F + fall * 0.3F, leap);
            Anim.blendX(leftShin, 0.9F + fall * 0.3F, leap);
            Anim.blendX(jaw, 0.4F + fall * 0.2F, leap);
        }

        float land = Anim.elapsed(entity.landAnimation, ageInTicks);
        if (land >= 0.0F) {
            float impact = 1.0F - Anim.window(land, 0.05F, 0.75F);
            hips.y += 4.0F * impact;
            Anim.blendX(torso, 1.0F, impact);
            Anim.blendRotation(head, -0.9F, yaw, 0.0F, impact);
            Anim.blendRotation(rightArm, -0.6F, 0.0F, 0.45F, impact);
            Anim.blendRotation(leftArm, -0.6F, 0.0F, -0.45F, impact);
            Anim.blendX(rightLeg, -1.0F, impact);
            Anim.blendX(leftLeg, -0.7F, impact);
            Anim.blendX(rightShin, 1.6F, impact);
            Anim.blendX(leftShin, 1.4F, impact);
            Anim.blendX(rightFoot, -0.5F, impact);
            Anim.blendX(leftFoot, -0.5F, impact);
        }
    }
}
