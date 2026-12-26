package com.eygarxion.deadmeridian.story;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

public final class StoryProgress extends SavedData {
    private static final String NAME = "deadmeridian_story";
    private static final int SHARED = Story.ALL_DNA | Story.MET | Story.CURED | Story.OPENED;

    private static final class Group {
        private int flags;
        private final Set<UUID> entitled = new HashSet<>();
    }

    private final Map<UUID, Group> groups = new HashMap<>();
    private final Map<UUID, UUID> lastGroup = new HashMap<>();
    private final Set<UUID> claimed = new HashSet<>();
    private UUID professor;
    private BlockPos professorHome;

    public static StoryProgress get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(new SavedData.Factory<>(StoryProgress::new, StoryProgress::load), NAME);
    }

    private static StoryProgress load(CompoundTag tag, HolderLookup.Provider registries) {
        StoryProgress loaded = new StoryProgress();
        for (Tag t : tag.getList("groups", Tag.TAG_COMPOUND)) {
            CompoundTag g = (CompoundTag) t;
            Group group = new Group();
            group.flags = g.getInt("flags");
            for (Tag id : g.getList("entitled", Tag.TAG_INT_ARRAY)) {
                group.entitled.add(NbtUtils.loadUUID(id));
            }
            loaded.groups.put(g.getUUID("id"), group);
        }
        for (Tag t : tag.getList("players", Tag.TAG_COMPOUND)) {
            CompoundTag p = (CompoundTag) t;
            loaded.lastGroup.put(p.getUUID("id"), p.getUUID("group"));
        }
        for (Tag id : tag.getList("claimed", Tag.TAG_INT_ARRAY)) {
            loaded.claimed.add(NbtUtils.loadUUID(id));
        }
        if (tag.hasUUID("professor")) {
            loaded.professor = tag.getUUID("professor");
        }
        loaded.professorHome = NbtUtils.readBlockPos(tag, "home").orElse(null);
        return loaded;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag saved = new ListTag();
        for (Map.Entry<UUID, Group> entry : groups.entrySet()) {
            CompoundTag g = new CompoundTag();
            g.putUUID("id", entry.getKey());
            g.putInt("flags", entry.getValue().flags);
            ListTag entitled = new ListTag();
            for (UUID id : entry.getValue().entitled) {
                entitled.add(NbtUtils.createUUID(id));
            }
            g.put("entitled", entitled);
            saved.add(g);
        }
        tag.put("groups", saved);
        ListTag players = new ListTag();
        for (Map.Entry<UUID, UUID> entry : lastGroup.entrySet()) {
            CompoundTag p = new CompoundTag();
            p.putUUID("id", entry.getKey());
            p.putUUID("group", entry.getValue());
            players.add(p);
        }
        tag.put("players", players);
        ListTag taken = new ListTag();
        for (UUID id : claimed) {
            taken.add(NbtUtils.createUUID(id));
        }
        tag.put("claimed", taken);
        if (professor != null) {
            tag.putUUID("professor", professor);
        }
        if (professorHome != null) {
            tag.put("home", NbtUtils.writeBlockPos(professorHome));
        }
        return tag;
    }

    private Group group(ServerPlayer player) {
        UUID id = player.getUUID();
        UUID now = StoryTeams.group(player);
        UUID last = lastGroup.get(id);
        Group current = groups.computeIfAbsent(now, key -> new Group());
        if (last == null) {
            int personal = Story.get(player) & SHARED;
            if (done(player, "classified") || (personal & Story.MET) != 0) {
                personal |= Story.OPENED;
            }
            if ((personal & Story.CURED) != 0) {
                claimed.add(id);
            }
            groups.computeIfAbsent(id, key -> new Group()).flags |= personal;
            lastGroup.put(id, now);
            setDirty();
        } else if (!last.equals(now)) {
            if (now.equals(id)) {
                Group previous = groups.get(last);
                if (previous != null) {
                    current.flags |= previous.flags;
                }
            }
            lastGroup.put(id, now);
            setDirty();
        }
        return current;
    }

    private static boolean done(ServerPlayer player, String path) {
        AdvancementHolder holder = player.server.getAdvancements().get(DeadMeridian.id("story/" + path));
        return holder != null && player.getAdvancements().getOrStartProgress(holder).isDone();
    }

    public static int flags(ServerPlayer player) {
        return get(player.server).group(player).flags;
    }

    public static boolean has(ServerPlayer player, int flag) {
        return (flags(player) & flag) != 0;
    }

    public static void add(ServerPlayer player, int flag) {
        StoryProgress progress = get(player.server);
        Group group = progress.group(player);
        if ((group.flags & flag) != flag) {
            group.flags |= flag;
            progress.setDirty();
        }
        for (ServerPlayer member : StoryTeams.online(player)) {
            sync(member, group.flags);
        }
    }

    public static void complete(ServerPlayer player) {
        StoryProgress progress = get(player.server);
        Group group = progress.group(player);
        if ((group.flags & Story.CURED) == 0) {
            group.entitled.addAll(StoryTeams.members(player));
            progress.setDirty();
        }
        add(player, Story.CURED);
    }

    public static boolean owed(ServerPlayer player) {
        StoryProgress progress = get(player.server);
        UUID id = player.getUUID();
        if (progress.claimed.contains(id)) {
            return false;
        }
        for (Group group : progress.groups.values()) {
            if (group.entitled.contains(id)) {
                return true;
            }
        }
        return false;
    }

    public static void claim(ServerPlayer player) {
        StoryProgress progress = get(player.server);
        if (progress.claimed.add(player.getUUID())) {
            progress.setDirty();
        }
    }

    public static void sync(ServerPlayer player) {
        sync(player, flags(player));
    }

    private static void sync(ServerPlayer player, int flags) {
        if ((flags & Story.OPENED) != 0) {
            Story.award(player, "classified");
        }
        if ((flags & Story.MET) != 0) {
            Story.award(player, "met_professor");
        }
        for (int i = 0; i < Story.BOSSES.size(); i++) {
            if ((flags & 1 << i) != 0) {
                Story.award(player, "dna_" + Story.BOSSES.get(i));
            }
        }
        if ((flags & Story.CURED) != 0) {
            Story.award(player, "cure");
        }
    }

    public UUID professor() {
        return professor;
    }

    public BlockPos professorHome() {
        return professorHome;
    }

    public void professor(UUID id, BlockPos home) {
        professor = id;
        professorHome = home;
        setDirty();
    }
}
