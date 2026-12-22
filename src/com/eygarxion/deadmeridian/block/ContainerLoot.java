package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.storage.loot.LootTable;
import java.util.Map;


public final class ContainerLoot {
    private static final Map<String, String> SHARED = Map.ofEntries(
            Map.entry("kitchen_sink", "kitchen_counter"),
            Map.entry("medical_crate", "medical_barrel"),
            Map.entry("medical_cart", "medical_barrel"),
            Map.entry("supply_crate_green", "relief"),
            Map.entry("supply_crate_blue", "relief"),
            Map.entry("relief_boxes", "relief"),
            Map.entry("show_trunk", "trunk"),
            Map.entry("toy_box", "trunk"),
            Map.entry("suitcase", "luggage"),
            Map.entry("duffel_bag", "luggage"),
            Map.entry("newspaper_box", "mailbox"),
            Map.entry("police_car", "police_car"),
            Map.entry("ambulance", "ambulance"),
            Map.entry("military_jeep", "military_vehicle"),
            Map.entry("military_truck", "military_vehicle"),
            Map.entry("helicopter_wreck", "helicopter_wreck"),
            Map.entry("truck_cab", "work_truck"),
            Map.entry("garbage_truck", "work_truck"));

    private ContainerLoot() {
    }

    public static ResourceKey<LootTable> forBlock(Block block) {
        String name = BuiltInRegistries.BLOCK.getKey(block).getPath();
        String table = SHARED.getOrDefault(name, block instanceof VehicleBlock ? "car" : name);
        return ResourceKey.create(Registries.LOOT_TABLE, DeadMeridian.id("containers/" + table));
    }
}
