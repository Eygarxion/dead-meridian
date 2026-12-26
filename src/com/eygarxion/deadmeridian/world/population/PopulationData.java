package com.eygarxion.deadmeridian.world.population;

import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashMap;
import java.util.Map;

public class PopulationData extends SavedData {
    private static final String NAME = "deadmeridian_population";

    public static final class State {
        boolean awake;
        ListTag pending = new ListTag();
        int base;
        int bandits;
        long cleared = -1;
        long banditsGone = -1;
        BoundingBox box;
    }

    final Map<Long, State> states = new HashMap<>();

    public static PopulationData get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(PopulationData::new, PopulationData::load, null), NAME);
    }

    private static PopulationData load(CompoundTag tag, HolderLookup.Provider registries) {
        PopulationData loaded = new PopulationData();
        for (Tag entry : tag.getList("cells", Tag.TAG_COMPOUND)) {
            CompoundTag c = (CompoundTag) entry;
            State state = new State();
            state.awake = c.getBoolean("awake");
            state.pending = c.getList("pending", Tag.TAG_COMPOUND);
            state.base = c.getInt("base");
            state.bandits = c.getInt("bandits");
            state.cleared = c.getLong("cleared");
            state.banditsGone = c.getLong("banditsGone");
            int[] b = c.getIntArray("box");
            state.box = b.length == 6 ? new BoundingBox(b[0], b[1], b[2], b[3], b[4], b[5]) : new BoundingBox(0, 0, 0, 0, 0, 0);
            loaded.states.put(c.getLong("key"), state);
        }
        return loaded;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag saved = new ListTag();
        states.forEach((key, state) -> {
            CompoundTag c = new CompoundTag();
            c.putLong("key", key);
            c.putBoolean("awake", state.awake);
            c.put("pending", state.pending);
            c.putInt("base", state.base);
            c.putInt("bandits", state.bandits);
            c.putLong("cleared", state.cleared);
            c.putLong("banditsGone", state.banditsGone);
            BoundingBox b = state.box;
            c.putIntArray("box", new int[]{b.minX(), b.minY(), b.minZ(), b.maxX(), b.maxY(), b.maxZ()});
            saved.add(c);
        });
        tag.put("cells", saved);
        return tag;
    }
}
