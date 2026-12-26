package com.eygarxion.deadmeridian.world;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

public class SafeZones extends SavedData {
    private static final String NAME = "deadmeridian_safe_zones";

    public static final class Zone {
        public final BlockPos center;
        public final int radius;
        public final int kind;
        public long populated;
        final Set<UUID> hostile = new HashSet<>();

        Zone(BlockPos center, int radius, int kind) {
            this.center = center;
            this.radius = radius;
            this.kind = kind;
        }

        public boolean contains(BlockPos pos) {
            int dx = pos.getX() - center.getX();
            int dz = pos.getZ() - center.getZ();
            return Math.abs(dx) <= radius && Math.abs(dz) <= radius;
        }

        public boolean contains(double x, double z, int margin) {
            return Math.abs(x - center.getX()) <= radius + margin && Math.abs(z - center.getZ()) <= radius + margin;
        }
    }

    private final List<Zone> zones = new ArrayList<>();

    public static SafeZones get(ServerLevel level) {
        return level.getServer().overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(SafeZones::new, SafeZones::load, null), NAME);
    }

    private static SafeZones load(CompoundTag tag, HolderLookup.Provider registries) {
        SafeZones data = new SafeZones();
        for (Tag t : tag.getList("zones", Tag.TAG_COMPOUND)) {
            CompoundTag z = (CompoundTag) t;
            Zone zone = new Zone(NbtUtils.readBlockPos(z, "c").orElse(BlockPos.ZERO), z.getInt("r"), z.getInt("k"));
            zone.populated = z.getLong("p");
            for (Tag id : z.getList("h", Tag.TAG_INT_ARRAY)) {
                zone.hostile.add(NbtUtils.loadUUID(id));
            }
            data.zones.add(zone);
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag list = new ListTag();
        for (Zone zone : zones) {
            CompoundTag z = new CompoundTag();
            z.put("c", NbtUtils.writeBlockPos(zone.center));
            z.putInt("r", zone.radius);
            z.putInt("k", zone.kind);
            z.putLong("p", zone.populated);
            ListTag ids = new ListTag();
            for (UUID id : zone.hostile) {
                ids.add(NbtUtils.createUUID(id));
            }
            z.put("h", ids);
            list.add(z);
        }
        tag.put("zones", list);
        return tag;
    }

    public List<Zone> zones() {
        return zones;
    }

    public Zone at(BlockPos pos) {
        for (Zone zone : zones) {
            if (zone.contains(pos)) {
                return zone;
            }
        }
        return null;
    }

    public Zone near(BlockPos pos, int margin) {
        for (Zone zone : zones) {
            if (zone.contains(pos.getX() + 0.5, pos.getZ() + 0.5, margin)) {
                return zone;
            }
        }
        return null;
    }

    public boolean inside(double x, double z, int margin) {
        for (Zone zone : zones) {
            if (zone.contains(x, z, margin)) {
                return true;
            }
        }
        return false;
    }

    public Zone register(BlockPos center, int radius, int kind) {
        for (int i = 0; i < zones.size(); i++) {
            Zone zone = zones.get(i);
            if (Math.abs(zone.center.getX() - center.getX()) + Math.abs(zone.center.getZ() - center.getZ()) < 16) {
                if (zone.center.equals(center) && zone.radius == radius) {
                    return zone;
                }
                Zone moved = new Zone(center, radius, kind);
                moved.hostile.addAll(zone.hostile);
                zones.set(i, moved);
                setDirty();
                return moved;
            }
        }
        Zone zone = new Zone(center, radius, kind);
        zones.add(zone);
        setDirty();
        return zone;
    }

    public boolean hostile(BlockPos post, UUID player) {
        Zone zone = at(post);
        return zone != null && zone.hostile.contains(player);
    }

    public void markHostile(BlockPos post, UUID player) {
        Zone zone = at(post);
        if (zone != null && zone.hostile.add(player)) {
            setDirty();
        }
    }

    public void markPopulated(Zone zone, long time) {
        zone.populated = time;
        setDirty();
    }
}
