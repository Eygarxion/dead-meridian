package com.eygarxion.deadmeridian.client.model.armor;

import com.eygarxion.deadmeridian.client.render.Bend;
import com.eygarxion.deadmeridian.client.rig.RigMesh;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;

import java.util.IdentityHashMap;
import java.util.Map;

public final class OutfitModel extends HumanoidModel<LivingEntity> {
    private final RigMesh mesh;
    private final int onHead;
    private final int onBody;
    private final int onRightArm;
    private final int onLeftArm;
    private final int onRightLeg;
    private final int onLeftLeg;
    private final Map<ModelPart, RigMesh.Slice[]> cut = new IdentityHashMap<>();

    OutfitModel(RigMesh mesh, EquipmentSlot slot) {
        super(frame());
        this.mesh = mesh;
        boolean chest = slot == EquipmentSlot.CHEST;
        boolean feet = slot == EquipmentSlot.FEET;
        boolean legs = slot == EquipmentSlot.LEGS || feet;
        onHead = slot == EquipmentSlot.HEAD ? mesh.bones.find("head") : -1;
        onBody = chest ? mesh.bones.find("body") : slot == EquipmentSlot.LEGS ? mesh.bones.find("hip") : -1;
        onRightArm = chest ? mesh.bones.find("arm_r") : -1;
        onLeftArm = chest ? mesh.bones.find("arm_l") : -1;
        onRightLeg = legs ? mesh.bones.find(feet ? "foot_r" : "leg_r") : -1;
        onLeftLeg = legs ? mesh.bones.find(feet ? "foot_l" : "leg_l") : -1;
    }

    private static ModelPart frame() {
        MeshDefinition mesh = new MeshDefinition();
        for (String part : new String[]{"head", "hat", "body", "right_arm", "left_arm", "right_leg", "left_leg"}) {
            mesh.getRoot().addOrReplaceChild(part, CubeListBuilder.create(), switch (part) {
                case "right_arm" -> PartPose.offset(-5.0F, 2.0F, 0.0F);
                case "left_arm" -> PartPose.offset(5.0F, 2.0F, 0.0F);
                case "right_leg" -> PartPose.offset(-1.9F, 12.0F, 0.0F);
                case "left_leg" -> PartPose.offset(1.9F, 12.0F, 0.0F);
                default -> PartPose.ZERO;
            });
        }
        return LayerDefinition.create(mesh, 16, 16).bakeRoot();
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer out, int light, int overlay, int color) {
        pose.pushPose();
        if (young) {
            pose.scale(0.75F, 0.75F, 0.75F);
            pose.translate(0.0F, 1.0F, 0.0F);
        }
        piece(head, pose, out, light, overlay, color);
        pose.popPose();
        pose.pushPose();
        if (young) {
            pose.scale(0.5F, 0.5F, 0.5F);
            pose.translate(0.0F, 1.5F, 0.0F);
        }
        piece(body, pose, out, light, overlay, color);
        piece(rightArm, pose, out, light, overlay, color);
        piece(leftArm, pose, out, light, overlay, color);
        piece(rightLeg, pose, out, light, overlay, color);
        piece(leftLeg, pose, out, light, overlay, color);
        pose.popPose();
    }

    private int bone(ModelPart part) {
        return part == head ? onHead : part == body ? onBody : part == rightArm ? onRightArm : part == leftArm ? onLeftArm
                : part == rightLeg ? onRightLeg : part == leftLeg ? onLeftLeg : -1;
    }

    public void piece(ModelPart part, PoseStack pose, VertexConsumer out, int light, int overlay, int color) {
        int bone = bone(part);
        if (bone < 0 || !part.visible) {
            return;
        }
        Bend bend = Bend.of(part);
        if (bend == null) {
            piece(part, bone, pose, out, light, overlay, color);
        } else {
            bend.draw(part, pose, out, (inner, cut) -> piece(part, bone, inner, cut, light, overlay, color));
        }
    }

    private void piece(ModelPart part, int bone, PoseStack pose, VertexConsumer out, int light, int overlay, int color) {
        pose.pushPose();
        part.translateAndRotate(pose);
        mesh.part(pose, bone, out, light, overlay, color);
        pose.popPose();
    }

    public void piece(ModelPart part, float[] joints, float lap, int stretch, PoseStack pose, VertexConsumer out, int light, int overlay, int color) {
        int bone = bone(part);
        if (bone < 0 || !part.visible) {
            return;
        }
        RigMesh.Slice[] slices = cut.computeIfAbsent(part, key -> mesh.slices(bone, joints, lap));
        pose.pushPose();
        part.translateAndRotate(pose);
        mesh.part(pose, slices[stretch], out, light, overlay, color);
        pose.popPose();
    }

    public float front(float x0, float x1, float y0, float y1) {
        return mesh.front(onBody, x0, x1, y0, y1);
    }
}
