package com.eygarxion.deadmeridian.client.model.armor;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import java.util.HashMap;
import java.util.Map;


public final class OutfitModels {
    private static final Map<String, HumanoidModel<LivingEntity>> CACHE = new HashMap<>();

    private OutfitModels() {
    }

    private static ModelLayerLocation layer(String set, EquipmentSlot slot) {
        return new ModelLayerLocation(DeadMeridian.id("outfit_" + set), slot.getName());
    }

    public static HumanoidModel<?> get(String set, EquipmentSlot slot, HumanoidModel<?> original) {
        if (slot.getType() != EquipmentSlot.Type.HUMANOID_ARMOR) {
            return original;
        }
        return CACHE.computeIfAbsent(set + "/" + slot.getName(),
                key -> new HumanoidModel<>(Minecraft.getInstance().getEntityModels().bakeLayer(layer(set, slot))));
    }

    public static void clearCache() {
        CACHE.clear();
    }

    public static void registerLayers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(layer("hazmat", EquipmentSlot.HEAD), OutfitModels::hazmatHead);
        event.registerLayerDefinition(layer("hazmat", EquipmentSlot.CHEST), OutfitModels::hazmatChest);
        event.registerLayerDefinition(layer("hazmat", EquipmentSlot.LEGS), OutfitModels::hazmatLegs);
        event.registerLayerDefinition(layer("hazmat", EquipmentSlot.FEET), OutfitModels::hazmatFeet);
        event.registerLayerDefinition(layer("police", EquipmentSlot.HEAD), OutfitModels::policeHead);
        event.registerLayerDefinition(layer("police", EquipmentSlot.CHEST), OutfitModels::policeChest);
        event.registerLayerDefinition(layer("police", EquipmentSlot.LEGS), OutfitModels::policeLegs);
        event.registerLayerDefinition(layer("police", EquipmentSlot.FEET), OutfitModels::policeFeet);
        event.registerLayerDefinition(layer("firefighter", EquipmentSlot.HEAD), OutfitModels::firefighterHead);
        event.registerLayerDefinition(layer("firefighter", EquipmentSlot.CHEST), OutfitModels::firefighterChest);
        event.registerLayerDefinition(layer("firefighter", EquipmentSlot.LEGS), OutfitModels::firefighterLegs);
        event.registerLayerDefinition(layer("firefighter", EquipmentSlot.FEET), OutfitModels::firefighterFeet);
        event.registerLayerDefinition(layer("desert", EquipmentSlot.HEAD), OutfitModels::desertHead);
        event.registerLayerDefinition(layer("desert", EquipmentSlot.CHEST), OutfitModels::desertChest);
        event.registerLayerDefinition(layer("desert", EquipmentSlot.LEGS), OutfitModels::desertLegs);
        event.registerLayerDefinition(layer("desert", EquipmentSlot.FEET), OutfitModels::desertFeet);
        event.registerLayerDefinition(layer("forest", EquipmentSlot.HEAD), OutfitModels::forestHead);
        event.registerLayerDefinition(layer("forest", EquipmentSlot.CHEST), OutfitModels::forestChest);
        event.registerLayerDefinition(layer("forest", EquipmentSlot.LEGS), OutfitModels::forestLegs);
        event.registerLayerDefinition(layer("forest", EquipmentSlot.FEET), OutfitModels::forestFeet);
        event.registerLayerDefinition(layer("night", EquipmentSlot.HEAD), OutfitModels::nightHead);
        event.registerLayerDefinition(layer("night", EquipmentSlot.CHEST), OutfitModels::nightChest);
        event.registerLayerDefinition(layer("night", EquipmentSlot.LEGS), OutfitModels::nightLegs);
        event.registerLayerDefinition(layer("night", EquipmentSlot.FEET), OutfitModels::nightFeet);
        event.registerLayerDefinition(layer("juggernaut", EquipmentSlot.HEAD), JuggernautModel::head);
        event.registerLayerDefinition(layer("juggernaut", EquipmentSlot.CHEST), JuggernautModel::chest);
        event.registerLayerDefinition(layer("juggernaut", EquipmentSlot.LEGS), JuggernautModel::legs);
        event.registerLayerDefinition(layer("juggernaut", EquipmentSlot.FEET), JuggernautModel::feet);
    }

    private static LayerDefinition hazmatHead() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F, new CubeDeformation(0.75F))
                .texOffs(40, 16).addBox(-3.0F, -6.6F, -5.5F, 6.0F, 4.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(54, 16).addBox(-2.0F, -2.9F, -6.3F, 4.0F, 3.0F, 2.0F),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        head.addOrReplaceChild("filter", CubeListBuilder.create()
                .texOffs(66, 16).addBox(-2.2F, -1.0F, -1.6F, 2.0F, 2.0F, 2.0F, new CubeDeformation(0.15F)),
                PartPose.offsetAndRotation(-2.5F, -1.4F, -5.3F, 0.0F, 0.663F, 0.0F));
        head.addOrReplaceChild("filter_m", CubeListBuilder.create()
                .texOffs(66, 16).mirror().addBox(0.2F, -1.0F, -1.6F, 2.0F, 2.0F, 2.0F, new CubeDeformation(0.15F)),
                PartPose.offsetAndRotation(2.5F, -1.4F, -5.3F, 0.0F, -0.663F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition hazmatChest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.32F))
                .texOffs(88, 0).addBox(-2.0F, 1.5F, 2.4F, 4.0F, 8.0F, 3.0F)
                .texOffs(74, 16).addBox(-1.0F, -0.2F, 3.0F, 2.0F, 2.0F, 2.0F, new CubeDeformation(-0.25F))
                .texOffs(82, 16).addBox(-1.0F, 4.0F, -3.0F, 2.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(56, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(0, 16).addBox(-3.0F, 6.4F, -2.0F, 4.0F, 4.0F, 4.0F, new CubeDeformation(0.55F)),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(56, 0).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(0, 16).mirror().addBox(-1.0F, 6.4F, -2.0F, 4.0F, 4.0F, 4.0F, new CubeDeformation(0.55F)),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition hazmatLegs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(16, 16).addBox(-4.0F, 8.0F, -2.0F, 8.0F, 4.0F, 4.0F, new CubeDeformation(0.26F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(72, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.28F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(72, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.28F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition hazmatFeet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(102, 0).addBox(-2.0F, 6.0F, -2.0F, 4.0F, 6.0F, 4.0F, new CubeDeformation(0.5F))
                .texOffs(88, 16).addBox(-2.0F, 10.0F, -3.2F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.3F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(102, 0).mirror().addBox(-2.0F, 6.0F, -2.0F, 4.0F, 6.0F, 4.0F, new CubeDeformation(0.5F))
                .texOffs(88, 16).mirror().addBox(-2.0F, 10.0F, -3.2F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.3F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition policeHead() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 16).addBox(-4.0F, -9.2F, -4.0F, 8.0F, 2.0F, 8.0F, new CubeDeformation(0.7F))
                .texOffs(16, 26).addBox(-1.0F, -10.3F, -5.2F, 2.0F, 2.0F, 1.0F, new CubeDeformation(-0.12F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        head.addOrReplaceChild("crown", CubeListBuilder.create()
                .texOffs(56, 0).addBox(-5.0F, -2.0F, -5.0F, 10.0F, 2.0F, 10.0F),
                PartPose.offsetAndRotation(0.0F, -9.7F, 0.3F, -0.14F, 0.0F, 0.0F));
        head.addOrReplaceChild("brim", CubeListBuilder.create()
                .texOffs(80, 16).addBox(-4.0F, -0.5F, -3.6F, 8.0F, 1.0F, 4.0F, new CubeDeformation(-0.12F)),
                PartPose.offsetAndRotation(0.0F, -7.1F, -4.7F, 0.262F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition policeChest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(96, 0).addBox(-4.0F, 0.6F, -2.0F, 8.0F, 8.0F, 4.0F, new CubeDeformation(0.8F))
                .texOffs(120, 16).addBox(-3.5F, 6.2F, -3.8F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(120, 16).mirror().addBox(1.5F, 6.2F, -3.8F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(0, 26).addBox(1.6F, 0.9F, -3.7F, 2.0F, 3.0F, 1.0F, new CubeDeformation(-0.08F))
                .texOffs(6, 26).addBox(2.9F, -1.6F, -3.5F, 1.0F, 3.0F, 1.0F, new CubeDeformation(-0.32F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(104, 16).addBox(-3.0F, -2.4F, -2.0F, 4.0F, 1.0F, 4.0F, new CubeDeformation(0.45F)),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(24, 0).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(104, 16).mirror().addBox(-1.0F, -2.4F, -2.0F, 4.0F, 1.0F, 4.0F, new CubeDeformation(0.45F)),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition policeLegs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(56, 16).addBox(-4.0F, 9.6F, -2.0F, 8.0F, 2.0F, 4.0F, new CubeDeformation(0.5F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(48, 16).addBox(-3.7F, 0.6F, -1.5F, 1.0F, 5.0F, 3.0F, new CubeDeformation(0.1F))
                .texOffs(10, 26).addBox(-3.6F, -1.3F, -0.4F, 1.0F, 2.0F, 2.0F, new CubeDeformation(-0.1F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(40, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition policeFeet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(32, 16).addBox(-2.0F, 7.0F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.45F))
                .texOffs(22, 26).addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(32, 16).mirror().addBox(-2.0F, 7.0F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.45F))
                .texOffs(22, 26).mirror().addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition firefighterHead() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(0, 16).addBox(-4.0F, -9.4F, -4.0F, 8.0F, 4.0F, 8.0F, new CubeDeformation(0.8F))
                .texOffs(32, 16).addBox(-1.0F, -11.7F, -5.0F, 2.0F, 2.0F, 10.0F, new CubeDeformation(-0.2F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        head.addOrReplaceChild("rim", CubeListBuilder.create()
                .texOffs(56, 0).addBox(-5.5F, -0.5F, -5.6F, 11.0F, 1.0F, 13.0F),
                PartPose.offsetAndRotation(0.0F, -5.0F, 0.0F, -0.122F, 0.0F, 0.0F));
        head.addOrReplaceChild("shield", CubeListBuilder.create()
                .texOffs(40, 28).addBox(-2.0F, -3.6F, -1.0F, 4.0F, 4.0F, 1.0F, new CubeDeformation(-0.1F)),
                PartPose.offsetAndRotation(0.0F, -6.6F, -4.9F, -0.244F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition firefighterChest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.5F))
                .texOffs(0, 28).addBox(-4.0F, -0.9F, -2.0F, 8.0F, 2.0F, 4.0F, new CubeDeformation(0.86F))
                .texOffs(56, 16).addBox(-1.0F, 1.6F, -3.1F, 2.0F, 10.0F, 1.0F, new CubeDeformation(-0.05F))
                .texOffs(50, 28).addBox(1.6F, 5.2F, -3.2F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.1F))
                .texOffs(62, 16).addBox(-2.0F, 2.0F, 2.6F, 4.0F, 7.0F, 3.0F, new CubeDeformation(-0.1F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(24, 28).addBox(-3.0F, 6.0F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.64F)),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(24, 0).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(24, 28).mirror().addBox(-1.0F, 6.0F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.64F)),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition firefighterLegs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(92, 16).addBox(-4.0F, 8.0F, -2.0F, 8.0F, 4.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.36F))
                .texOffs(56, 28).addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(40, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.36F))
                .texOffs(56, 28).mirror().addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition firefighterFeet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(76, 16).addBox(-2.0F, 6.0F, -2.0F, 4.0F, 6.0F, 4.0F, new CubeDeformation(0.56F))
                .texOffs(66, 28).addBox(-2.0F, 10.0F, -3.3F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.3F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(76, 16).mirror().addBox(-2.0F, 6.0F, -2.0F, 4.0F, 6.0F, 4.0F, new CubeDeformation(0.56F))
                .texOffs(66, 28).mirror().addBox(-2.0F, 10.0F, -3.3F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.3F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition desertHead() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(56, 0).addBox(-4.0F, -8.7F, -4.0F, 8.0F, 5.0F, 8.0F, new CubeDeformation(0.85F))
                .texOffs(0, 24).addBox(-1.0F, -8.4F, -5.7F, 2.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F))
                .texOffs(26, 16).addBox(-5.4F, -5.3F, -1.5F, 1.0F, 3.0F, 3.0F)
                .texOffs(26, 16).mirror().addBox(4.4F, -5.3F, -1.5F, 1.0F, 3.0F, 3.0F)
                .texOffs(26, 24).addBox(-3.0F, -8.0F, -5.75F, 6.0F, 2.0F, 1.0F, new CubeDeformation(-0.05F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition desertChest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(88, 0).addBox(-4.0F, 0.8F, -2.0F, 8.0F, 8.0F, 4.0F, new CubeDeformation(0.85F))
                .texOffs(100, 16).addBox(-3.7F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(100, 16).mirror().addBox(1.7F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(106, 16).addBox(-1.0F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(6, 24).addBox(-2.0F, 1.7F, -3.7F, 4.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F))
                .texOffs(8, 16).addBox(-2.6F, 1.6F, 2.9F, 4.0F, 6.0F, 1.0F)
                .texOffs(90, 16).addBox(2.0F, 0.4F, 2.9F, 2.0F, 4.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(96, 16).addBox(3.1F, -3.4F, 3.1F, 1.0F, 4.0F, 1.0F, new CubeDeformation(-0.34F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(34, 16).addBox(-3.0F, 3.8F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(50, 16).addBox(-3.0F, 8.4F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(24, 0).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(34, 16).mirror().addBox(-1.0F, 3.8F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(50, 16).mirror().addBox(-1.0F, 8.4F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition desertLegs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(66, 16).addBox(-4.0F, 9.6F, -2.0F, 8.0F, 2.0F, 4.0F, new CubeDeformation(0.5F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(112, 16).addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(0, 16).addBox(-3.7F, 0.6F, -1.5F, 1.0F, 5.0F, 3.0F, new CubeDeformation(0.1F))
                .texOffs(122, 16).addBox(-3.6F, -1.3F, -0.4F, 1.0F, 2.0F, 2.0F, new CubeDeformation(-0.1F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(40, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(112, 16).mirror().addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(18, 16).addBox(2.7F, 1.0F, -1.5F, 1.0F, 4.0F, 3.0F, new CubeDeformation(0.1F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition desertFeet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(112, 0).addBox(-2.0F, 7.4F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.44F))
                .texOffs(16, 24).addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(112, 0).mirror().addBox(-2.0F, 7.4F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.44F))
                .texOffs(16, 24).mirror().addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition forestHead() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(56, 0).addBox(-4.0F, -8.7F, -4.0F, 8.0F, 5.0F, 8.0F, new CubeDeformation(0.85F))
                .texOffs(0, 24).addBox(-1.0F, -8.4F, -5.7F, 2.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F))
                .texOffs(26, 16).addBox(-5.4F, -5.3F, -1.5F, 1.0F, 3.0F, 3.0F)
                .texOffs(26, 16).mirror().addBox(4.4F, -5.3F, -1.5F, 1.0F, 3.0F, 3.0F)
                .texOffs(26, 24).addBox(-3.0F, -8.0F, -5.75F, 6.0F, 2.0F, 1.0F, new CubeDeformation(-0.05F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition forestChest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(88, 0).addBox(-4.0F, 0.8F, -2.0F, 8.0F, 8.0F, 4.0F, new CubeDeformation(0.85F))
                .texOffs(100, 16).addBox(-3.7F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(100, 16).mirror().addBox(1.7F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(106, 16).addBox(-1.0F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(6, 24).addBox(-2.0F, 1.7F, -3.7F, 4.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F))
                .texOffs(8, 16).addBox(-2.6F, 1.6F, 2.9F, 4.0F, 6.0F, 1.0F)
                .texOffs(90, 16).addBox(2.0F, 0.4F, 2.9F, 2.0F, 4.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(96, 16).addBox(3.1F, -3.4F, 3.1F, 1.0F, 4.0F, 1.0F, new CubeDeformation(-0.34F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(34, 16).addBox(-3.0F, 3.8F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(50, 16).addBox(-3.0F, 8.4F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(24, 0).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(34, 16).mirror().addBox(-1.0F, 3.8F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(50, 16).mirror().addBox(-1.0F, 8.4F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition forestLegs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(66, 16).addBox(-4.0F, 9.6F, -2.0F, 8.0F, 2.0F, 4.0F, new CubeDeformation(0.5F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(112, 16).addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(0, 16).addBox(-3.7F, 0.6F, -1.5F, 1.0F, 5.0F, 3.0F, new CubeDeformation(0.1F))
                .texOffs(122, 16).addBox(-3.6F, -1.3F, -0.4F, 1.0F, 2.0F, 2.0F, new CubeDeformation(-0.1F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(40, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(112, 16).mirror().addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(18, 16).addBox(2.7F, 1.0F, -1.5F, 1.0F, 4.0F, 3.0F, new CubeDeformation(0.1F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition forestFeet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(112, 0).addBox(-2.0F, 7.4F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.44F))
                .texOffs(16, 24).addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(112, 0).mirror().addBox(-2.0F, 7.4F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.44F))
                .texOffs(16, 24).mirror().addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition nightHead() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.addOrReplaceChild("head", CubeListBuilder.create()
                .texOffs(88, 0).addBox(-4.0F, -8.7F, -4.0F, 8.0F, 5.0F, 8.0F, new CubeDeformation(0.85F))
                .texOffs(80, 28).addBox(-1.0F, -8.4F, -5.7F, 2.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F))
                .texOffs(66, 16).addBox(-5.4F, -5.3F, -1.5F, 1.0F, 3.0F, 3.0F)
                .texOffs(66, 16).mirror().addBox(4.4F, -5.3F, -1.5F, 1.0F, 3.0F, 3.0F)
                .texOffs(56, 0).addBox(-4.0F, -8.0F, -4.0F, 8.0F, 8.0F, 8.0F, new CubeDeformation(0.55F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        head.addOrReplaceChild("visor", CubeListBuilder.create()
                .texOffs(62, 28).addBox(-4.0F, -3.0F, -1.0F, 8.0F, 3.0F, 1.0F, new CubeDeformation(-0.05F)),
                PartPose.offsetAndRotation(0.0F, -7.6F, -5.0F, -0.663F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition nightChest() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-4.0F, 0.0F, -2.0F, 8.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(0, 16).addBox(-4.0F, 0.8F, -2.0F, 8.0F, 8.0F, 4.0F, new CubeDeformation(0.85F))
                .texOffs(34, 28).addBox(-3.7F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(34, 28).mirror().addBox(1.7F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(40, 28).addBox(-1.0F, 5.3F, -4.0F, 2.0F, 3.0F, 1.0F, new CubeDeformation(0.12F))
                .texOffs(86, 28).addBox(-2.0F, 1.7F, -3.7F, 4.0F, 2.0F, 1.0F, new CubeDeformation(-0.1F))
                .texOffs(48, 16).addBox(-2.6F, 1.6F, 2.9F, 4.0F, 6.0F, 1.0F)
                .texOffs(24, 28).addBox(2.0F, 0.4F, 2.9F, 2.0F, 4.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(30, 28).addBox(3.1F, -3.4F, 3.1F, 1.0F, 4.0F, 1.0F, new CubeDeformation(-0.34F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create()
                .texOffs(24, 0).addBox(-3.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(74, 16).addBox(-3.0F, 3.8F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(90, 16).addBox(-3.0F, 8.4F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create()
                .texOffs(24, 0).mirror().addBox(-1.0F, -2.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.3F))
                .texOffs(74, 16).mirror().addBox(-1.0F, 3.8F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.42F))
                .texOffs(90, 16).mirror().addBox(-1.0F, 8.4F, -2.0F, 4.0F, 2.0F, 4.0F, new CubeDeformation(0.4F)),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition nightLegs() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 28).addBox(-4.0F, 9.6F, -2.0F, 8.0F, 2.0F, 4.0F, new CubeDeformation(0.5F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(40, 0).addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(46, 28).addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(40, 16).addBox(-3.7F, 0.6F, -1.5F, 1.0F, 5.0F, 3.0F, new CubeDeformation(0.1F))
                .texOffs(56, 28).addBox(-3.6F, -1.3F, -0.4F, 1.0F, 2.0F, 2.0F, new CubeDeformation(-0.1F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(40, 0).mirror().addBox(-2.0F, 0.0F, -2.0F, 4.0F, 12.0F, 4.0F, new CubeDeformation(0.27F))
                .texOffs(46, 28).mirror().addBox(-2.0F, 3.6F, -3.0F, 4.0F, 3.0F, 1.0F, new CubeDeformation(0.05F))
                .texOffs(58, 16).addBox(2.7F, 1.0F, -1.5F, 1.0F, 4.0F, 3.0F, new CubeDeformation(0.1F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }

    private static LayerDefinition nightFeet() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("hat", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("body", CubeListBuilder.create(),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(),
                PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(),
                PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create()
                .texOffs(24, 16).addBox(-2.0F, 7.4F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.44F))
                .texOffs(96, 28).addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create()
                .texOffs(24, 16).mirror().addBox(-2.0F, 7.4F, -2.0F, 4.0F, 5.0F, 4.0F, new CubeDeformation(0.44F))
                .texOffs(96, 28).mirror().addBox(-2.0F, 10.0F, -3.1F, 4.0F, 2.0F, 1.0F, new CubeDeformation(0.25F)),
                PartPose.offset(1.9F, 12.0F, 0.0F));
        return LayerDefinition.create(mesh, 128, 64);
    }
}
