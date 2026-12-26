package com.eygarxion.deadmeridian.world;

import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashSet;
import java.util.Set;

public class GarrisonData extends SavedData {
    private static final String NAME = "deadmeridian_garrison";
    private final Set<Long> bosses = new HashSet<>();

    public static GarrisonData get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(GarrisonData::new, GarrisonData::load, null), NAME);
    }

    private static GarrisonData load(CompoundTag tag, HolderLookup.Provider registries) {
        GarrisonData garrisons = new GarrisonData();
        for (long key : tag.getLongArray("bosses")) {
            garrisons.bosses.add(key);
        }
        return garrisons;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLongArray("bosses", bosses.stream().mapToLong(Long::longValue).toArray());
        return tag;
    }

    public boolean bossPlaced(long key) {
        return bosses.contains(key);
    }

    public void markBoss(long key) {
        bosses.add(key);
        setDirty();
    }
}
