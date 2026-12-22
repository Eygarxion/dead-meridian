package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.entity.Professor;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;


public class ProfessorModel extends HumanoidModel<Professor> {
    private final ModelPart rightForearm;
    private final ModelPart leftForearm;

    public ProfessorModel(ModelPart root) {
        super(root);
        rightForearm = rightArm.getChild("right_forearm");
        leftForearm = leftArm.getChild("left_forearm");
    }

    @Override
    public void setupAnim(Professor professor, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        super.setupAnim(professor, limbSwing, limbSwingAmount, ageInTicks, netHeadYaw, headPitch);
        float breath = Mth.sin(ageInTicks * 0.07F);
        head.xRot += 0.08F;
        rightLeg.xRot = 0.0F;
        leftLeg.xRot = 0.0F;
        if (professor.talking()) {
            float t = ageInTicks * 0.22F;
            rightArm.z = 0.0F;
            leftArm.z = 0.0F;
            rightArm.xRot = -0.35F + Mth.sin(t) * 0.25F;
            rightArm.yRot = -0.1F;
            rightArm.zRot = 0.08F;
            rightForearm.xRot = -0.9F + Mth.sin(t * 1.7F) * 0.35F;
            leftArm.xRot = -0.15F + Mth.sin(t * 0.8F + 1.5F) * 0.15F;
            leftArm.zRot = -0.06F;
            leftForearm.xRot = -0.5F + Mth.sin(t * 1.3F + 0.6F) * 0.2F;
            head.xRot += Mth.sin(ageInTicks * 0.45F) * 0.06F;
            head.zRot = Mth.sin(ageInTicks * 0.13F) * 0.05F;
        } else {
            rightArm.xRot = 0.35F + breath * 0.02F;
            leftArm.xRot = 0.35F - breath * 0.02F;
            rightArm.yRot = 0.55F;
            leftArm.yRot = -0.55F;
            rightArm.zRot = 0.18F;
            leftArm.zRot = -0.18F;
            rightForearm.xRot = 0.0F;
            leftForearm.xRot = 0.0F;
            rightArm.z = 1.2F;
            leftArm.z = 1.2F;
        }
        hat.copyFrom(head);
    }
}
