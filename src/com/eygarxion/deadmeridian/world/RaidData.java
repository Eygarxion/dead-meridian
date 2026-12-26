package com.eygarxion.deadmeridian.world;

import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

public class RaidData extends SavedData {
    private static final String NAME = "deadmeridian_raids";
    private long next = -1;
    private final Set<UUID> warned = new HashSet<>();
    private int sinceBoss;

    public static RaidData get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(new Factory<>(RaidData::new, RaidData::load), NAME);
    }

    private static RaidData load(CompoundTag tag, HolderLookup.Provider registries) {
        RaidData raids = new RaidData();
        raids.next = tag.contains("Next") ? tag.getLong("Next") : -1;
        raids.sinceBoss = tag.getInt("SinceBoss");
        return raids;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putLong("Next", next);
        tag.putInt("SinceBoss", sinceBoss);
        return tag;
    }

    public long next() {
        return next;
    }

    public void schedule(long time) {
        next = time;
        warned.clear();
        setDirty();
    }

    public boolean warn(UUID player) {
        return warned.add(player);
    }

    public boolean bossNext(int every) {
        return sinceBoss + 1 >= every;
    }

    public boolean bossDue(int every) {
        sinceBoss = sinceBoss + 1 >= every ? 0 : sinceBoss + 1;
        setDirty();
        return sinceBoss == 0;
    }
}
