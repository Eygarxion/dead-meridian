package com.eygarxion.deadmeridian.client.model.armor;

import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;


public final class JuggernautModel {
    private JuggernautModel() {
    }

    public static LayerDefinition head() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(68, 0).addBox(-5.0F, -8.85F, -5.0F, 10.0F, 6.0F, 10.0F, new CubeDeformation(-0.1F, 0.25F, -0.1F))
                .texOffs(20, 18).addBox(-4.5F, -2.45F, -5.2F, 9.0F, 3.0F, 10.0F, new CubeDeformation(0.2F, 0.15F, -0.1F))
                .texOffs(72, 86).addBox(-5.0F, -7.05F, -5.6F, 10.0F, 1.0F, 1.0F, new CubeDeformation(-0.05F, -0.15F, -0.3F))
                .texOffs(34, 82).addBox(-4.0F, -6.25F, -5.625F, 8.0F, 2.0F, 1.0F, new CubeDeformation(0.0F, -0.05F, -0.275F))
                .texOffs(94, 86).addBox(-5.0F, -4.5F, -5.6F, 10.0F, 1.0F, 1.0F, new CubeDeformation(-0.05F, -0.2F, -0.3F))
                .texOffs(68, 44).addBox(4.8F, -6.4F, -2.75F, 1.0F, 4.0F, 5.0F, new CubeDeformation(-0.1F, 0.2F, -0.15F))
                .texOffs(80, 44).addBox(-5.8F, -6.4F, -2.75F, 1.0F, 4.0F, 5.0F, new CubeDeformation(-0.1F, 0.2F, -0.15F))
                .texOffs(96, 33).addBox(-1.0F, -9.9F, -4.55F, 2.0F, 1.0F, 9.0F, new CubeDeformation(0.0F, -0.2F, -0.15F))
                .texOffs(28, 86).addBox(-2.0F, -2.2F, -5.75F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.0F, 0.0F, -0.35F))
                .texOffs(38, 76).addBox(-3.5F, -8.25F, 4.65F, 7.0F, 4.0F, 1.0F, new CubeDeformation(0.0F, 0.25F, -0.25F))
                .texOffs(10, 82).addBox(4.75F, -5.6F, -4.4F, 1.0F, 2.0F, 2.0F, new CubeDeformation(-0.25F, 0.0F, -0.2F))
                .texOffs(16, 82).addBox(-5.75F, -5.6F, -4.4F, 1.0F, 2.0F, 2.0F, new CubeDeformation(-0.25F, 0.0F, -0.2F))
                .texOffs(48, 86).addBox(2.3F, -1.5F, 4.45F, 1.0F, 1.0F, 2.0F, new CubeDeformation(0.1F, 0.1F, -0.25F)), PartPose.ZERO);
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("body", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(), PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(), PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(), PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(), PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    public static LayerDefinition chest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.5F, -0.6F, -2.5F, 9.0F, 13.0F, 5.0F, new CubeDeformation(0.1F, 0.0F, 0.1F))
                .texOffs(68, 69).addBox(-4.5F, 0.1F, -3.6F, 9.0F, 6.0F, 1.0F, new CubeDeformation(-0.2F, -0.1F, 0.0F))
                .texOffs(52, 82).addBox(-4.0F, 6.1F, -3.5F, 8.0F, 2.0F, 1.0F, new CubeDeformation(-0.2F, 0.1F, -0.1F))
                .texOffs(70, 82).addBox(-3.5F, 8.3F, -3.4F, 7.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F, 0.1F, -0.2F))
                .texOffs(48, 44).addBox(-4.5F, 0.4F, 2.65F, 9.0F, 8.0F, 1.0F, new CubeDeformation(-0.2F, 0.2F, 0.05F))
                .texOffs(88, 69).addBox(-2.5F, 1.2F, 3.65F, 5.0F, 6.0F, 1.0F, new CubeDeformation(0.1F, -0.2F, -0.05F))
                .texOffs(92, 44).addBox(-4.5F, -1.65F, -3.0F, 9.0F, 2.0F, 6.0F, new CubeDeformation(0.0F, 0.05F, 0.1F))
                .texOffs(40, 33).addBox(4.35F, 2.8F, -2.5F, 1.0F, 6.0F, 5.0F, new CubeDeformation(-0.25F, 0.2F, -0.1F))
                .texOffs(52, 33).addBox(-5.35F, 2.8F, -2.5F, 1.0F, 6.0F, 5.0F, new CubeDeformation(-0.25F, 0.2F, -0.1F))
                .texOffs(44, 61).addBox(2.25F, -0.85F, -4.2F, 1.0F, 7.0F, 1.0F, new CubeDeformation(0.05F, 0.05F, -0.4F))
                .texOffs(48, 61).addBox(-3.25F, -0.85F, -4.2F, 1.0F, 7.0F, 1.0F, new CubeDeformation(0.05F, 0.05F, -0.4F))
                .texOffs(0, 89).addBox(2.25F, 2.6F, -4.4F, 1.0F, 1.0F, 1.0F, new CubeDeformation(0.2F, 0.0F, -0.35F))
                .texOffs(4, 89).addBox(-3.25F, 2.6F, -4.4F, 1.0F, 1.0F, 1.0F, new CubeDeformation(0.2F, 0.0F, -0.35F))
                .texOffs(54, 86).addBox(-3.6F, 6.2F, -4.15F, 2.0F, 2.0F, 1.0F, new CubeDeformation(0.0F, -0.2F, -0.25F))
                .texOffs(60, 86).addBox(1.6F, 6.2F, -4.15F, 2.0F, 2.0F, 1.0F, new CubeDeformation(0.0F, -0.2F, -0.25F))
                .texOffs(116, 86).addBox(-1.0F, 2.2F, -4.325F, 2.0F, 1.0F, 1.0F, new CubeDeformation(0.2F, 0.2F, -0.275F))
                .texOffs(38, 86).addBox(-2.0F, 6.8F, 4.45F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.2F, -0.2F, -0.15F)), PartPose.ZERO);
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(28, 0).addBox(-3.5F, -2.5F, -2.5F, 5.0F, 13.0F, 5.0F, new CubeDeformation(0.1F, 0.1F, 0.1F))
                .texOffs(58, 18).addBox(-5.0F, -3.6F, -3.5F, 7.0F, 5.0F, 7.0F, new CubeDeformation(-0.1F, -0.1F, -0.1F))
                .texOffs(52, 53).addBox(-4.6F, 1.15F, -3.0F, 6.0F, 2.0F, 6.0F, new CubeDeformation(-0.1F, -0.15F, 0.0F))
                .texOffs(24, 69).addBox(-4.0F, 4.35F, -1.95F, 6.0F, 2.0F, 5.0F, new CubeDeformation(-0.1F, 0.05F, 0.05F))
                .texOffs(0, 44).addBox(-4.0F, 6.2F, -3.0F, 6.0F, 3.0F, 6.0F, new CubeDeformation(-0.1F, -0.2F, -0.05F))
                .texOffs(100, 53).addBox(-4.0F, 8.95F, -3.0F, 6.0F, 2.0F, 6.0F, new CubeDeformation(-0.2F, -0.05F, -0.2F))
                .texOffs(86, 82).addBox(-4.0F, 9.5F, -3.0F, 6.0F, 1.0F, 2.0F, new CubeDeformation(-0.05F, -0.1F, 0.0F))
                .texOffs(100, 69).addBox(-4.0F, 3.15F, -2.5F, 6.0F, 1.0F, 5.0F, new CubeDeformation(-0.25F, -0.05F, 0.2F)), PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(48, 0).addBox(-1.5F, -2.5F, -2.5F, 5.0F, 13.0F, 5.0F, new CubeDeformation(0.1F, 0.1F, 0.1F))
                .texOffs(86, 18).addBox(-2.0F, -3.6F, -3.5F, 7.0F, 5.0F, 7.0F, new CubeDeformation(-0.1F, -0.1F, -0.1F))
                .texOffs(76, 53).addBox(-1.4F, 1.15F, -3.0F, 6.0F, 2.0F, 6.0F, new CubeDeformation(-0.1F, -0.15F, 0.0F))
                .texOffs(46, 69).addBox(-2.0F, 4.35F, -1.95F, 6.0F, 2.0F, 5.0F, new CubeDeformation(-0.1F, 0.05F, 0.05F))
                .texOffs(24, 44).addBox(-2.0F, 6.2F, -3.0F, 6.0F, 3.0F, 6.0F, new CubeDeformation(-0.1F, -0.2F, -0.05F))
                .texOffs(0, 61).addBox(-2.0F, 8.95F, -3.0F, 6.0F, 2.0F, 6.0F, new CubeDeformation(-0.2F, -0.05F, -0.2F))
                .texOffs(102, 82).addBox(-2.0F, 9.5F, -3.0F, 6.0F, 1.0F, 2.0F, new CubeDeformation(-0.05F, -0.1F, 0.0F))
                .texOffs(0, 76).addBox(-2.0F, 3.15F, -2.5F, 6.0F, 1.0F, 5.0F, new CubeDeformation(-0.25F, -0.05F, 0.2F)), PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(), PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(), PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    public static LayerDefinition legs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(64, 33).addBox(-5.0F, 8.6F, -3.0F, 10.0F, 4.0F, 6.0F, new CubeDeformation(-0.2F, 0.0F, -0.2F))
                .texOffs(0, 82).addBox(-2.0F, 10.2F, -3.65F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.2F, 0.2F, -0.15F))
                .texOffs(22, 82).addBox(2.8F, 9.0F, -3.45F, 2.0F, 3.0F, 1.0F, new CubeDeformation(-0.2F, -0.2F, -0.35F))
                .texOffs(28, 82).addBox(-4.8F, 9.0F, -3.45F, 2.0F, 3.0F, 1.0F, new CubeDeformation(-0.2F, -0.2F, -0.35F))
                .texOffs(66, 86).addBox(-4.5F, 10.0F, 2.7F, 2.0F, 2.0F, 1.0F, new CubeDeformation(0.1F, 0.0F, -0.1F))
                .texOffs(122, 86).addBox(-1.0F, 10.3F, -4.125F, 2.0F, 1.0F, 1.0F, new CubeDeformation(-0.2F, 0.1F, -0.375F)), PartPose.ZERO);
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(), PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(), PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(108, 0).addBox(-2.5F, -0.2F, -2.5F, 5.0F, 10.0F, 5.0F, new CubeDeformation(0.05F, 0.2F, 0.05F))
                .texOffs(54, 76).addBox(-2.5F, 0.7F, -3.475F, 5.0F, 4.0F, 1.0F, new CubeDeformation(0.1F, 0.1F, -0.075F))
                .texOffs(24, 61).addBox(-3.425F, 1.0F, -2.0F, 1.0F, 4.0F, 4.0F, new CubeDeformation(-0.125F, 0.2F, 0.2F))
                .texOffs(78, 76).addBox(-2.5F, 4.9F, -3.675F, 5.0F, 3.0F, 1.0F, new CubeDeformation(0.2F, -0.1F, 0.125F))
                .texOffs(52, 61).addBox(-3.0F, 2.1F, -3.0F, 6.0F, 1.0F, 6.0F, new CubeDeformation(-0.25F, -0.1F, -0.25F))
                .texOffs(22, 76).addBox(-3.875F, 1.4F, -1.5F, 1.0F, 3.0F, 3.0F, new CubeDeformation(-0.425F, -0.2F, 0.1F)), PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(0, 18).addBox(-2.5F, -0.2F, -2.5F, 5.0F, 10.0F, 5.0F, new CubeDeformation(0.05F, 0.2F, 0.05F))
                .texOffs(66, 76).addBox(-2.5F, 0.7F, -3.475F, 5.0F, 4.0F, 1.0F, new CubeDeformation(0.1F, 0.1F, -0.075F))
                .texOffs(34, 61).addBox(2.425F, 1.0F, -2.0F, 1.0F, 4.0F, 4.0F, new CubeDeformation(-0.125F, 0.2F, 0.2F))
                .texOffs(90, 76).addBox(-2.5F, 4.9F, -3.675F, 5.0F, 3.0F, 1.0F, new CubeDeformation(0.2F, -0.1F, 0.125F))
                .texOffs(76, 61).addBox(-3.0F, 2.1F, -3.0F, 6.0F, 1.0F, 6.0F, new CubeDeformation(-0.25F, -0.1F, -0.25F))
                .texOffs(30, 76).addBox(2.875F, 1.4F, -1.5F, 1.0F, 3.0F, 3.0F, new CubeDeformation(-0.425F, -0.2F, 0.1F)), PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    public static LayerDefinition feet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("body", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(), PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(), PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(0, 33).addBox(-2.5F, 6.425F, -2.5F, 5.0F, 6.0F, 5.0F, new CubeDeformation(0.2F, 0.025F, 0.2F))
                .texOffs(102, 76).addBox(-2.5F, 7.55F, -3.625F, 5.0F, 3.0F, 1.0F, new CubeDeformation(0.15F, -0.25F, -0.075F))
                .texOffs(100, 61).addBox(-3.0F, 8.25F, -3.0F, 6.0F, 1.0F, 6.0F, new CubeDeformation(-0.2F, -0.15F, -0.2F))
                .texOffs(8, 89).addBox(-3.375F, 8.25F, -0.9F, 1.0F, 1.0F, 1.0F, new CubeDeformation(-0.425F, -0.1F, 0.1F))
                .texOffs(0, 86).addBox(-3.0F, 10.375F, -3.8F, 6.0F, 2.0F, 1.0F, new CubeDeformation(-0.25F, 0.075F, 0.1F))
                .texOffs(0, 53).addBox(-3.0F, 11.65F, -4.075F, 6.0F, 1.0F, 7.0F, new CubeDeformation(-0.15F, -0.05F, -0.075F)), PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(20, 33).addBox(-2.5F, 6.425F, -2.5F, 5.0F, 6.0F, 5.0F, new CubeDeformation(0.2F, 0.025F, 0.2F))
                .texOffs(114, 76).addBox(-2.5F, 7.55F, -3.625F, 5.0F, 3.0F, 1.0F, new CubeDeformation(0.15F, -0.25F, -0.075F))
                .texOffs(0, 69).addBox(-3.0F, 8.25F, -3.0F, 6.0F, 1.0F, 6.0F, new CubeDeformation(-0.2F, -0.15F, -0.2F))
                .texOffs(12, 89).addBox(2.375F, 8.25F, -0.9F, 1.0F, 1.0F, 1.0F, new CubeDeformation(-0.425F, -0.1F, 0.1F))
                .texOffs(14, 86).addBox(-3.0F, 10.375F, -3.8F, 6.0F, 2.0F, 1.0F, new CubeDeformation(-0.25F, 0.075F, 0.1F))
                .texOffs(26, 53).addBox(-3.0F, 11.65F, -4.075F, 6.0F, 1.0F, 7.0F, new CubeDeformation(-0.15F, -0.05F, -0.075F)), PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 128);
    }
}
