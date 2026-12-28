package com.eygarxion.deadmeridian.story;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.Chunks;
import com.eygarxion.deadmeridian.world.structure.Clearings;
import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import com.eygarxion.deadmeridian.world.structure.UniquePlacement;
import com.mojang.logging.LogUtils;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.saveddata.SavedData;
import net.neoforged.neoforge.event.level.LevelEvent;
import org.slf4j.Logger;

public final class ProfessorZone {
    private ProfessorZone() {
    }

    private static final Logger LOGGER = LogUtils.getLogger();
    private static final int CLEARING = 52;

    public static void prepare(LevelEvent.Load event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        StructureSet set = level.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(DeadMeridian.id("professor_zone"));
        if (set == null || !(set.placement() instanceof UniquePlacement placement)) {
            return;
        }
        Saved saved = level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Saved::new, Saved::load), "deadmeridian_professor_zone");
        if (saved.chunk != null) {
            placement.assign(level.getSeed(), saved.chunk);
            if (saved.site == null) {
                saved.site = site(level, set, saved.chunk);
                saved.setDirty();
            }
            clear(saved.site);
            return;
        }
        long started = System.nanoTime();
        boolean legacy = level.getGameTime() > 0;
        ChunkPos chunk = legacy ? placement.legacyTarget(level.getSeed(), level.getChunkSource().randomState().sampler())
                : placement.target(level.getSeed(), level.getChunkSource().getGenerator(), level.getChunkSource().randomState());
        placement.assign(level.getSeed(), chunk);
        saved.chunk = chunk;
        saved.site = site(level, set, chunk);
        saved.setDirty();
        clear(saved.site);
        LOGGER.info("[structures] Professor zone at {} {} ({}, {} ms)", saved.site.getX(), saved.site.getZ(),
                legacy ? "existing world" : "new search", (System.nanoTime() - started) / 1_000_000);
    }

    private static void clear(BlockPos site) {
        Clearings.reset();
        Clearings.add(site.getX(), site.getZ(), CLEARING);
    }

    private static BlockPos site(ServerLevel level, StructureSet set, ChunkPos chunk) {
        int x = chunk.getMiddleBlockX();
        int z = chunk.getMiddleBlockZ();
        if (set.structures().get(0).structure().value() instanceof FlatJigsawStructure flat && flat.forced() && flat.profile().isPresent()) {
            ChunkGenerator generator = level.getChunkSource().getGenerator();
            int half = flat.profile().get().extent();
            int[] best = FlatJigsawStructure.settle(generator, LevelHeightAccessor.create(generator.getMinY(), generator.getGenDepth()),
                    level.getChunkSource().randomState(), x, z, half, half);
            x = best[0];
            z = best[1];
        }
        return new BlockPos(x, 0, z);
    }

    private static final class Saved extends SavedData {
        private ChunkPos chunk;
        private BlockPos site;

        private static Saved load(CompoundTag tag, HolderLookup.Provider registries) {
            Saved saved = new Saved();
            if (tag.contains("x")) {
                saved.chunk = new ChunkPos(tag.getInt("x"), tag.getInt("z"));
            }
            if (tag.contains("sx")) {
                saved.site = new BlockPos(tag.getInt("sx"), 0, tag.getInt("sz"));
            }
            return saved;
        }

        @Override
        public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
            if (chunk != null) {
                tag.putInt("x", chunk.x);
                tag.putInt("z", chunk.z);
            }
            if (site != null) {
                tag.putInt("sx", site.getX());
                tag.putInt("sz", site.getZ());
            }
            return tag;
        }
    }

    public static BlockPos locate(MinecraftServer server) {
        ServerLevel overworld = server.overworld();
        StructureSet set = overworld.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(DeadMeridian.id("professor_zone"));
        if (set == null || !(set.placement() instanceof UniquePlacement placement)) {
            return null;
        }
        Saved saved = overworld.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Saved::new, Saved::load), "deadmeridian_professor_zone");
        ChunkPos chunk = placement.target(overworld.getChunkSource().getGeneratorState());
        int x = saved.site != null ? saved.site.getX() : chunk.getMiddleBlockX();
        int z = saved.site != null ? saved.site.getZ() : chunk.getMiddleBlockZ();
        int y = Chunks.ready(overworld, new BlockPos(x, 0, z)) ? overworld.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) : 80;
        return new BlockPos(x, y, z);
    }
}
