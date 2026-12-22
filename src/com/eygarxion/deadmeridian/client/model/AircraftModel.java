package com.eygarxion.deadmeridian.client.model;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Aircraft;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;


public class AircraftModel extends EntityModel<Aircraft> {
    public static final ModelLayerLocation GYROCOPTER = new ModelLayerLocation(DeadMeridian.id("gyrocopter"), "main");
    public static final ModelLayerLocation HUEY = new ModelLayerLocation(DeadMeridian.id("huey"), "main");

    private final ModelPart root;
    private final ModelPart rotor;
    private final ModelPart tail;
    private final ModelPart glass;

    public AircraftModel(ModelPart model) {
        root = model;
        glass = model.getChild("glass");
        rotor = model.getChild("rotor");
        tail = model.getChild("tail_rotor");
    }

    public static LayerDefinition gyrocopter() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(402, 0).addBox(11.0F, -6.0F, 2.0F, 3.0F, 6.0F, 6.0F)
                .texOffs(420, 0).addBox(-14.0F, -6.0F, 2.0F, 3.0F, 6.0F, 6.0F)
                .texOffs(424, 44).addBox(5.0F, -6.0F, 4.0F, 6.0F, 2.0F, 2.0F)
                .texOffs(440, 44).addBox(-11.0F, -6.0F, 4.0F, 6.0F, 2.0F, 2.0F)
                .texOffs(70, 44).addBox(-1.0F, -4.0F, -26.0F, 2.0F, 4.0F, 4.0F)
                .texOffs(152, 44).addBox(-1.0F, -8.0F, -25.0F, 2.0F, 4.0F, 2.0F)
                .texOffs(148, 0).addBox(-6.0F, -9.0F, -22.0F, 12.0F, 3.0F, 38.0F)
                .texOffs(366, 0).addBox(-6.0F, -18.0F, -26.0F, 12.0F, 9.0F, 6.0F)
                .texOffs(48, 44).addBox(-4.0F, -16.0F, -29.0F, 8.0F, 6.0F, 3.0F)
                .texOffs(0, 0).addBox(5.0F, -17.0F, -20.0F, 1.0F, 8.0F, 36.0F)
                .texOffs(74, 0).addBox(-6.0F, -17.0F, -20.0F, 1.0F, 8.0F, 36.0F)
                .texOffs(456, 44).addBox(-5.0F, -19.0F, -20.0F, 10.0F, 2.0F, 2.0F)
                .texOffs(478, 0).addBox(-4.0F, -11.0F, -14.0F, 8.0F, 2.0F, 8.0F)
                .texOffs(438, 0).addBox(-4.0F, -21.0F, -6.0F, 8.0F, 10.0F, 2.0F)
                .texOffs(0, 44).addBox(-4.0F, -13.0F, 5.0F, 8.0F, 2.0F, 8.0F)
                .texOffs(458, 0).addBox(-4.0F, -23.0F, 13.0F, 8.0F, 10.0F, 2.0F)
                .texOffs(248, 0).addBox(-1.0F, -42.0F, 15.0F, 2.0F, 29.0F, 2.0F)
                .texOffs(160, 44).addBox(-2.0F, -44.0F, 14.0F, 4.0F, 2.0F, 4.0F)
                .texOffs(328, 0).addBox(-5.0F, -20.0F, 17.0F, 10.0F, 10.0F, 9.0F)
                .texOffs(480, 44).addBox(-2.0F, -14.0F, 26.0F, 4.0F, 3.0F, 1.0F)
                .texOffs(256, 0).addBox(-1.0F, -14.0F, 26.0F, 2.0F, 2.0F, 24.0F)
                .texOffs(308, 0).addBox(-1.0F, -30.0F, 46.0F, 2.0F, 18.0F, 8.0F)
                .texOffs(32, 44).addBox(-1.0F, -12.0F, 48.0F, 2.0F, 4.0F, 6.0F)
                .texOffs(82, 44).addBox(-9.0F, -14.0F, 44.0F, 18.0F, 1.0F, 6.0F), PartPose.ZERO);
        root.addOrReplaceChild("glass", CubeListBuilder.create().texOffs(130, 44).addBox(-5.0F, -25.0F, -21.0F, 10.0F, 6.0F, 1.0F), PartPose.ZERO);
        root.addOrReplaceChild("rotor", CubeListBuilder.create()
                .texOffs(176, 44).addBox(-2.0F, -2.0F, -2.0F, 4.0F, 2.0F, 4.0F)
                .texOffs(192, 44).addBox(-56.0F, -1.0F, -2.0F, 54.0F, 1.0F, 4.0F)
                .texOffs(308, 44).addBox(2.0F, -1.0F, -2.0F, 54.0F, 1.0F, 4.0F), PartPose.offset(0.0F, -44.0F, 16.0F));
        root.addOrReplaceChild("tail_rotor", CubeListBuilder.create()
                .texOffs(490, 44).addBox(-1.0F, -1.0F, 0.0F, 2.0F, 2.0F, 2.0F)
                .texOffs(0, 54).addBox(-14.0F, -1.0F, 0.0F, 28.0F, 2.0F, 1.0F), PartPose.offset(0.0F, -15.0F, 28.0F));
        return LayerDefinition.create(mesh, 512, 512);
    }

    public static LayerDefinition huey() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-17.0F, -2.0F, -34.0F, 2.0F, 2.0F, 64.0F)
                .texOffs(132, 0).addBox(15.0F, -2.0F, -34.0F, 2.0F, 2.0F, 64.0F)
                .texOffs(166, 178).addBox(-17.0F, -4.0F, -38.0F, 2.0F, 2.0F, 4.0F)
                .texOffs(178, 178).addBox(15.0F, -4.0F, -38.0F, 2.0F, 2.0F, 4.0F)
                .texOffs(480, 154).addBox(-15.0F, -9.0F, -18.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(488, 154).addBox(13.0F, -9.0F, -18.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(496, 154).addBox(-15.0F, -9.0F, 14.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(504, 154).addBox(13.0F, -9.0F, 14.0F, 2.0F, 7.0F, 2.0F)
                .texOffs(0, 66).addBox(-13.0F, -12.0F, -26.0F, 26.0F, 4.0F, 50.0F)
                .texOffs(152, 66).addBox(-12.0F, -8.0F, -22.0F, 24.0F, 2.0F, 42.0F)
                .texOffs(264, 0).addBox(-13.0F, -18.0F, -26.0F, 1.0F, 6.0F, 50.0F)
                .texOffs(366, 0).addBox(12.0F, -18.0F, -26.0F, 1.0F, 6.0F, 50.0F)
                .texOffs(262, 120).addBox(-12.0F, -20.0F, -34.0F, 24.0F, 12.0F, 8.0F)
                .texOffs(92, 154).addBox(-10.0F, -18.0F, -38.0F, 20.0F, 8.0F, 4.0F)
                .texOffs(190, 178).addBox(-12.0F, -24.0F, -26.0F, 24.0F, 4.0F, 2.0F)
                .texOffs(284, 66).addBox(-13.0F, -36.0F, -14.0F, 26.0F, 2.0F, 38.0F)
                .texOffs(350, 120).addBox(-13.0F, -34.0F, -24.0F, 1.0F, 16.0F, 2.0F)
                .texOffs(356, 120).addBox(12.0F, -34.0F, -24.0F, 1.0F, 16.0F, 2.0F)
                .texOffs(362, 120).addBox(-13.0F, -34.0F, -6.0F, 1.0F, 16.0F, 2.0F)
                .texOffs(368, 120).addBox(12.0F, -34.0F, -6.0F, 1.0F, 16.0F, 2.0F)
                .texOffs(374, 120).addBox(-13.0F, -24.0F, 12.0F, 1.0F, 6.0F, 12.0F)
                .texOffs(400, 120).addBox(12.0F, -24.0F, 12.0F, 1.0F, 6.0F, 12.0F)
                .texOffs(426, 120).addBox(-13.0F, -34.0F, 12.0F, 1.0F, 4.0F, 12.0F)
                .texOffs(452, 120).addBox(12.0F, -34.0F, 12.0F, 1.0F, 4.0F, 12.0F)
                .texOffs(0, 169).addBox(-13.0F, -30.0F, 12.0F, 1.0F, 6.0F, 3.0F)
                .texOffs(8, 169).addBox(12.0F, -30.0F, 12.0F, 1.0F, 6.0F, 3.0F)
                .texOffs(16, 169).addBox(-13.0F, -30.0F, 21.0F, 1.0F, 6.0F, 3.0F)
                .texOffs(24, 169).addBox(12.0F, -30.0F, 21.0F, 1.0F, 6.0F, 3.0F)
                .texOffs(182, 120).addBox(-12.0F, -34.0F, 22.0F, 24.0F, 22.0F, 2.0F)
                .texOffs(412, 66).addBox(-8.0F, -44.0F, -8.0F, 16.0F, 8.0F, 30.0F)
                .texOffs(242, 178).addBox(-6.0F, -43.0F, -9.0F, 12.0F, 5.0F, 1.0F)
                .texOffs(408, 154).addBox(-3.0F, -42.0F, 22.0F, 6.0F, 4.0F, 6.0F)
                .texOffs(432, 154).addBox(-2.0F, -50.0F, -2.0F, 4.0F, 6.0F, 4.0F)
                .texOffs(448, 154).addBox(-4.0F, -52.0F, -4.0F, 8.0F, 2.0F, 8.0F)
                .texOffs(0, 120).addBox(-5.0F, -32.0F, 24.0F, 10.0F, 12.0F, 22.0F)
                .texOffs(74, 120).addBox(-4.0F, -31.0F, 46.0F, 8.0F, 9.0F, 20.0F)
                .texOffs(130, 120).addBox(-3.0F, -30.0F, 66.0F, 6.0F, 6.0F, 20.0F)
                .texOffs(234, 120).addBox(-1.0F, -42.0F, 74.0F, 2.0F, 12.0F, 12.0F)
                .texOffs(326, 120).addBox(-1.0F, -52.0F, 80.0F, 2.0F, 10.0F, 10.0F)
                .texOffs(92, 169).addBox(-12.0F, -27.0F, 64.0F, 24.0F, 2.0F, 6.0F)
                .texOffs(152, 169).addBox(-2.0F, -50.0F, 84.0F, 4.0F, 4.0F, 4.0F)
                .texOffs(280, 154).addBox(2.0F, -15.0F, -18.0F, 8.0F, 3.0F, 8.0F)
                .texOffs(312, 154).addBox(-10.0F, -15.0F, -18.0F, 8.0F, 3.0F, 8.0F)
                .texOffs(52, 154).addBox(2.0F, -27.0F, -10.0F, 8.0F, 12.0F, 2.0F)
                .texOffs(72, 154).addBox(-10.0F, -27.0F, -10.0F, 8.0F, 12.0F, 2.0F)
                .texOffs(344, 154).addBox(-12.0F, -15.0F, 8.0F, 24.0F, 3.0F, 8.0F)
                .texOffs(0, 154).addBox(-12.0F, -28.0F, 16.0F, 24.0F, 13.0F, 2.0F), PartPose.ZERO);
        root.addOrReplaceChild("glass", CubeListBuilder.create()
                .texOffs(140, 154).addBox(-11.0F, -26.0F, -32.0F, 22.0F, 6.0F, 6.0F)
                .texOffs(196, 154).addBox(-12.0F, -34.0F, -26.0F, 24.0F, 8.0F, 4.0F)
                .texOffs(32, 169).addBox(-11.0F, -35.0F, -22.0F, 22.0F, 1.0F, 8.0F)
                .texOffs(252, 154).addBox(-13.0F, -30.0F, 15.0F, 1.0F, 6.0F, 6.0F)
                .texOffs(266, 154).addBox(12.0F, -30.0F, 15.0F, 1.0F, 6.0F, 6.0F), PartPose.ZERO);
        root.addOrReplaceChild("rotor", CubeListBuilder.create()
                .texOffs(168, 169).addBox(-3.0F, -2.0F, -3.0F, 6.0F, 2.0F, 6.0F)
                .texOffs(192, 169).addBox(-80.0F, -1.0F, -3.0F, 77.0F, 1.0F, 6.0F)
                .texOffs(0, 178).addBox(3.0F, -1.0F, -3.0F, 77.0F, 1.0F, 6.0F), PartPose.offset(0.0F, -52.0F, 0.0F));
        root.addOrReplaceChild("tail_rotor", CubeListBuilder.create()
                .texOffs(268, 178).addBox(0.0F, -1.0F, -1.0F, 2.0F, 2.0F, 2.0F)
                .texOffs(64, 120).addBox(1.0F, -14.0F, -2.0F, 1.0F, 28.0F, 4.0F), PartPose.offset(3.0F, -48.0F, 86.0F));
        return LayerDefinition.create(mesh, 512, 512);
    }

    @Override
    public void setupAnim(Aircraft aircraft, float limbSwing, float limbSwingAmount, float ageInTicks, float netHeadYaw, float headPitch) {
        float spin = Mth.lerp(ageInTicks - aircraft.tickCount, aircraft.rotorO, aircraft.rotor);
        rotor.yRot = spin;
        if (aircraft.kind == Aircraft.Kind.GYROCOPTER) {
            tail.zRot = spin * 2.2F;
        } else {
            tail.xRot = spin * 2.2F;
        }
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        glass.visible = false;
        root.render(pose, buffer, light, overlay, color);
        glass.visible = true;
    }

    public void renderGlass(PoseStack pose, VertexConsumer buffer, int light, int overlay) {
        glass.render(pose, buffer, light, overlay, -1);
    }
}
