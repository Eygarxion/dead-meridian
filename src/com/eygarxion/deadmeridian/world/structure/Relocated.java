package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;

import java.util.List;

public final class Relocated {
    private static final String BUILDINGS = "deadmeridian_buildings";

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
