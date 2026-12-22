package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.entity.Turned;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;


public class TurnedModel extends PlayerModel<Turned> {
    private static final int ROT_TINT = 0xFF9DC48A;

    public TurnedModel(ModelPart root, boolean slim) {
        super(root, slim);
    }

    @Override
    public void setupAnim(Turned entity, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        resetPose();
        Anim.Gait gait = Anim.Gait.of(entity, limbSwing, limbSwingAmount, ageInTicks, 0.9F);
        float yaw = netHeadYaw * Mth.DEG_TO_RAD;
        head.yRot = yaw;
        head.xRot = headPitch * Mth.DEG_TO_RAD + 0.15F;
        head.zRot = Mth.sin(ageInTicks * 0.05F + Anim.seed(entity)) * 0.12F;
        gait.head(head, yaw);
        body.xRot = 0.12F;
        body.yRot = Mth.sin(Mth.PI / 4.0F + gait.step()) / 10.0F * gait.speed();
        float sway = gait.sway();
        float bob = gait.bob();
        for (ModelPart part : new ModelPart[]{head, body, rightArm, leftArm}) {
            part.x += sway;
            part.y += bob;
        }
        head.z -= 1.2F;
        rightArm.z -= 1.0F;
        leftArm.z -= 1.0F;
        gait.legs(rightLeg, leftLeg);
        if (entity.isAggressive()) {
            float reach = Mth.sin(ageInTicks * 0.25F) * 0.1F;
            rightArm.xRot = -1.3F + reach;
            leftArm.xRot = -1.3F - reach;
            gait.arms(rightArm, leftArm, 0.0F);
        } else {
            gait.arms(rightArm, leftArm, 0.25F);
            leftArm.zRot -= 0.08F;
        }
        if (attackTime > 0.0F) {
            float strike = Mth.sin(attackTime * Mth.PI);
            rightArm.xRot -= strike * 1.0F;
            leftArm.xRot -= strike * 0.8F;
        }
        hat.copyFrom(head);
        jacket.copyFrom(body);
        leftSleeve.copyFrom(leftArm);
        rightSleeve.copyFrom(rightArm);
        leftPants.copyFrom(leftLeg);
        rightPants.copyFrom(rightLeg);
    }

    private void resetPose() {
        for (ModelPart part : new ModelPart[]{head, hat, body, jacket, rightArm, leftArm, rightSleeve, leftSleeve, rightLeg, leftLeg, rightPants, leftPants}) {
            part.resetPose();
        }
    }

    @Override
    public void renderToBuffer(PoseStack poseStack, VertexConsumer buffer, int light, int overlay, int color) {
        super.renderToBuffer(poseStack, buffer, light, overlay, FastColor.ARGB32.multiply(color, ROT_TINT));
    }

    public void renderOverlay(PoseStack poseStack, VertexConsumer buffer, int light, int overlay) {
        super.renderToBuffer(poseStack, buffer, light, overlay, 0xFFFFFFFF);
    }
}
