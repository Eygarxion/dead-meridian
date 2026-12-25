package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.model.BanditModel;
import com.eygarxion.deadmeridian.client.model.armor.OutfitModel;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.renderer.RenderType;
import org.joml.Quaternionf;


final class BentArmor extends Model {
    private final ClipConsumer clip = new ClipConsumer();
    private final Quaternionf bend = new Quaternionf();
    private HumanoidModel<?> armor;
    private BanditModel source;

    BentArmor() {
        super(RenderType::armorCutoutNoCull);
    }

    BentArmor wrap(HumanoidModel<?> armor, BanditModel source) {
        this.armor = armor;
        this.source = source;
        return this;
    }

    @Override
    public void renderToBuffer(PoseStack poseStack, VertexConsumer out, int light, int overlay, int color) {
        draw(armor.head, poseStack, out, light, overlay, color);
        draw(armor.hat, poseStack, out, light, overlay, color);
        draw(armor.body, poseStack, out, light, overlay, color);
        limb(armor.rightArm, source.rightForearm, poseStack, out, light, overlay, color);
        limb(armor.leftArm, source.leftForearm, poseStack, out, light, overlay, color);
        limb(armor.rightLeg, source.rightShin, poseStack, out, light, overlay, color);
        limb(armor.leftLeg, source.leftShin, poseStack, out, light, overlay, color);
    }

    private void limb(ModelPart part, ModelPart joint, PoseStack poseStack, VertexConsumer out, int light, int overlay, int color) {
        if (!part.visible) {
            return;
        }
        poseStack.pushPose();
        part.translateAndRotate(poseStack);
        PartPose pose = part.storePose();
        part.loadPose(PartPose.ZERO);
        float y = joint.y / 16.0F;
        float z = joint.z / 16.0F;
        draw(part, poseStack, clip.begin(out, poseStack.last().pose(), y, true), light, overlay, color);
        poseStack.translate(0.0F, y, z);
        poseStack.mulPose(bend.rotationZYX(joint.zRot, joint.yRot, joint.xRot));
        poseStack.translate(0.0F, -y, -z);
        draw(part, poseStack, clip.begin(out, poseStack.last().pose(), y, false), light, overlay, color);
        part.loadPose(pose);
        poseStack.popPose();
    }

    private void draw(ModelPart part, PoseStack poseStack, VertexConsumer out, int light, int overlay, int color) {
        if (armor instanceof OutfitModel outfit) {
            outfit.piece(part, poseStack, out, light, overlay, color);
        } else {
            part.render(poseStack, out, light, overlay, color);
        }
    }
}
