package com.eygarxion.deadmeridian.client.model.armor;

import com.eygarxion.deadmeridian.client.rig.RigMesh;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.entity.EquipmentSlot;

import java.util.HashMap;
import java.util.Map;

public final class OutfitModels {
    private static final String[] SETS = {"hazmat", "police", "firefighter", "camouflage", "gore", "desert", "forest", "night", "juggernaut"};
    private static final Map<String, OutfitModel> MODELS = new HashMap<>();

    private OutfitModels() {
    }

    public static void load(ResourceManager manager) {
        MODELS.clear();
        for (String set : SETS) {
            RigMesh mesh = RigMesh.load(manager, "outfit_" + set, "models/armor/" + set);
            for (EquipmentSlot slot : new EquipmentSlot[]{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}) {
                MODELS.put(key(set, slot), new OutfitModel(mesh, slot));
            }
        }
    }

    private static String key(String set, EquipmentSlot slot) {
        return set + "/" + slot.getName();
    }

    public static OutfitModel of(String set, EquipmentSlot slot) {
        return MODELS.get(key(set, slot));
    }

    public static HumanoidModel<?> get(String set, EquipmentSlot slot, HumanoidModel<?> original) {
        OutfitModel model = of(set, slot);
        return model == null ? original : model;
    }
}
