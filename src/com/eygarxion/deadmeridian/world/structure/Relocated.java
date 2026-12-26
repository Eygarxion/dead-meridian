package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;

import java.util.List;
import java.util.Set;

public final class Relocated {
    private static final String BUILDINGS = "deadmeridian_buildings";
    public static final Set<String> NAMES = Set.of("gas_station", "hospital", "house", "military_base", "prison", "radio_tower",
            "research_facility", "safe_zone_desert", "safe_zone_plains", "school", "scrapyard", "waste_depot", "sites", "safe_zones");

    private Relocated() {
    }

    public static String id(String id) {
        int split = id.indexOf(':');
        return split > 0 && id.substring(0, split).equals(BUILDINGS) ? DeadMeridian.MOD_ID + id.substring(split) : id;
    }

    public static boolean ours(ResourceLocation id) {
        return id.getNamespace().equals(DeadMeridian.MOD_ID);
    }

    public static void upgrade(CompoundTag chunk) {
        CompoundTag structures = chunk.getCompound("structures");
        CompoundTag starts = structures.getCompound("starts");
        for (String key : List.copyOf(starts.getAllKeys())) {
            if (!id(key).equals(key)) {
                CompoundTag start = starts.getCompound(key);
                start.putString("id", id(start.getString("id")));
                starts.remove(key);
                starts.put(id(key), start);
            }
        }
        CompoundTag references = structures.getCompound("References");
        for (String key : List.copyOf(references.getAllKeys())) {
            if (!id(key).equals(key)) {
                references.put(id(key), references.get(key));
                references.remove(key);
            }
        }
    }
}
