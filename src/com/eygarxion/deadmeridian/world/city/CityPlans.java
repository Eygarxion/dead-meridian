package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.structure.Distribution;
import com.eygarxion.deadmeridian.world.structure.StructureConfig;
import com.eygarxion.deadmeridian.world.structure.TerrainCache;
import com.eygarxion.deadmeridian.world.structure.layout.Layout;
import com.mojang.logging.LogUtils;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.QuartPos;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.neoforge.event.server.ServerAboutToStartEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import org.slf4j.Logger;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.IntStream;

public final class CityPlans {
    public static final ResourceKey<StructureSet> SET = ResourceKey.create(Registries.STRUCTURE_SET, DeadMeridian.id("cities"));
    public static final ResourceKey<Structure> CITY = ResourceKey.create(Registries.STRUCTURE, DeadMeridian.id("city"));
    private static final Map<Long, CityPlan> CACHE = new ConcurrentHashMap<>();
    private static final int PROFESSOR_GAP = 96;
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final Set<Long> PENDING = ConcurrentHashMap.newKeySet();
    private static volatile Path store;

    private CityPlans() {
    }

    public static void invalidate() {
        CACHE.clear();
    }

    public static void attach(ServerAboutToStartEvent event) {
        CACHE.clear();
        PENDING.clear();
        store = event.getServer().getWorldPath(LevelResource.ROOT).resolve("data").resolve("deadmeridian_city_plans");
    }

    public static void detach(ServerStoppedEvent event) {
        store = null;
        CACHE.clear();
        PENDING.clear();
    }

    public static CityPlan ready(long seed, ChunkPos center, ChunkGenerator generator, RandomState random, LevelHeightAccessor heights,
            HolderSet<Biome> biomes, RegistryAccess registries) {
        long key = CityPlan.mix(seed, center.x, 0, center.z);
        CityPlan plan = CACHE.get(key);
        if (plan == null && PENDING.add(key)) {
            CompletableFuture.runAsync(() -> get(seed, center, generator, random, heights, biomes, registries)).whenComplete((done, error) -> {
                PENDING.remove(key);
                if (error != null) {
                    LOGGER.error("City plan failed at {}", center, error);
                }
            });
        }
        return plan;
    }

    private static final class Sampler implements CityPlan.Terrain {
        private static final int WORTH_KEEPING = 200;
        private final long seed;
        private final ChunkPos center;
        private final ChunkGenerator generator;
        private final RandomState random;
        private final LevelHeightAccessor heights;
        private final Map<Long, Integer> known = new ConcurrentHashMap<>();
        private final int loaded;
        private final int bias;

        Sampler(long seed, ChunkPos center, ChunkGenerator generator, RandomState random, LevelHeightAccessor heights) {
            this.seed = seed;
            this.center = center;
            this.generator = generator;
            this.random = random;
            this.heights = heights;
            load();
            this.loaded = known.size();
            this.bias = loaded > 0 ? 0 : bias();
        }

        private int bias() {
            int[] gaps = new int[9];
            int found = 0;
            for (int i = 0; i < gaps.length; i++) {
                int x = center.getMiddleBlockX() + (i % 3 - 1) * 90;
                int z = center.getMiddleBlockZ() + (i / 3 - 1) * 90;
                int guess = TerrainCache.dry(generator, x, z, heights, random);
                if (guess == TerrainCache.WET) {
                    continue;
                }
                int real = TerrainCache.exactDry(generator, x, z, heights, random);
                if (real != TerrainCache.WET) {
                    gaps[found++] = real - guess;
                }
            }
            Arrays.sort(gaps, 0, found);
            return found < 3 ? 0 : gaps[found / 2];
        }

        private static long key(int x, int z) {
            return (long) x << 32 | z & 0xFFFFFFFFL;
        }

        private int column(int x, int z) {
            return known.computeIfAbsent(key(x, z), k -> {
                int dry = TerrainCache.dry(generator, x, z, heights, random);
                return dry == TerrainCache.WET ? TerrainCache.top(generator, x, z, heights, random) << 1 | 1 : dry + bias << 1;
            });
        }

        @Override
        public int top(int x, int z) {
            return column(x, z) >> 1;
        }

        @Override
        public boolean wet(int x, int z, int top) {
            return (column(x, z) & 1) != 0;
        }

        @Override
        public void warm(int[] xs, int[] zs) {
            IntStream.range(0, xs.length).parallel().forEach(i -> column(xs[i], zs[i]));
        }

        private Path file() {
            Path root = store;
            return root == null ? null : root.resolve(center.x + "_" + center.z + ".bin");
        }

        private void load() {
            Path file = file();
            if (file == null || !Files.isRegularFile(file)) {
                return;
            }
            try (DataInputStream in = new DataInputStream(new BufferedInputStream(Files.newInputStream(file)))) {
                if (in.readLong() != seed) {
                    return;
                }
                int count = in.readInt();
                for (int i = 0; i < count; i++) {
                    known.put(in.readLong(), in.readInt());
                }
            } catch (IOException e) {
                known.clear();
            }
        }

        void store() {
            Path file = file();
            if (file == null || known.size() < WORTH_KEEPING || known.size() == loaded) {
                return;
            }
            try {
                Files.createDirectories(file.getParent());
                try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(file)))) {
                    out.writeLong(seed);
                    out.writeInt(known.size());
                    for (Map.Entry<Long, Integer> entry : known.entrySet()) {
                        out.writeLong(entry.getKey());
                        out.writeInt(entry.getValue());
                    }
                }
            } catch (IOException e) {
                LOGGER.warn("Could not save city plan samples for {}", center, e);
            }
        }
    }

    public static CityPlan get(long seed, ChunkPos center, ChunkGenerator generator, RandomState random, LevelHeightAccessor heights,
            HolderSet<Biome> biomes, RegistryAccess registries) {
        long key = CityPlan.mix(seed, center.x, 0, center.z);
        CityPlan plan = CACHE.get(key);
        if (plan != null) {
            return plan;
        }
        if (CACHE.size() > 2048) {
            CACHE.values().removeIf(cached -> !cached.valid);
        }
        plan = CACHE.computeIfAbsent(key, k -> compute(seed, center, generator, random, heights, biomes, registries));
        return plan;
    }

    private static final Set<Long> FORCED = ConcurrentHashMap.newKeySet();
    private static final Set<Long> HARD = ConcurrentHashMap.newKeySet();

    public static void force(long seed, ChunkPos center) {
        long key = CityPlan.mix(seed, center.x, 0, center.z);
        if (FORCED.add(key)) {
            CACHE.remove(key);
        }
    }

    public static void forceHard(long seed, ChunkPos center) {
        force(seed, center);
        if (HARD.add(CityPlan.mix(seed, center.x, 0, center.z))) {
            CACHE.remove(CityPlan.mix(seed, center.x, 0, center.z));
        }
    }

    public static boolean hard(long seed, ChunkPos center) {
        return HARD.contains(CityPlan.mix(seed, center.x, 0, center.z));
    }

    public static boolean forced(long seed, ChunkPos center) {
        return FORCED.contains(CityPlan.mix(seed, center.x, 0, center.z));
    }

    public static boolean likely(long seed, ChunkPos center) {
        return forced(seed, center) || new Random(CityPlan.mix(seed, center.x, 7, center.z)).nextDouble() < StructureConfig.settings().cityDensity();
    }

    public static void forget(long seed, ChunkPos center) {
        long key = CityPlan.mix(seed, center.x, 0, center.z);
        FORCED.remove(key);
        HARD.remove(key);
        CACHE.remove(key);
    }

    private static CityPlan compute(long seed, ChunkPos center, ChunkGenerator generator, RandomState random, LevelHeightAccessor heights,
            HolderSet<Biome> biomes, RegistryAccess registries) {
        if (!likely(seed, center)) {
            return CityPlan.invalid();
        }
        Layout.Site professor = Distribution.professor(registries, generator, random, seed);
        if (professor != null) {
            int reach = CityPlan.DISTRICT * 16 * CityPlan.DISTRICT_REACH + CityPlan.DISTRICT * 8 + PROFESSOR_GAP;
            int half = professor.profile().extent() + professor.slack();
            if (Math.abs(professor.x() - center.getMiddleBlockX()) < reach + half
                    && Math.abs(professor.z() - center.getMiddleBlockZ()) < reach + half) {
                return CityPlan.invalid();
            }
        }
        Sampler terrain = new Sampler(seed, center, generator, random, heights);
        boolean lenient = forced(seed, center);
        Holder<Biome> guess = generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(center.getMiddleBlockX()),
                QuartPos.fromBlock(generator.getSeaLevel() + 4), QuartPos.fromBlock(center.getMiddleBlockZ()), random.sampler());
        if (!lenient && !biomes.contains(guess)) {
            return CityPlan.invalid();
        }
        CityPlan plan = CityPlan.create(seed, center.getMiddleBlockX(), center.getMiddleBlockZ(), terrain, generator.getSeaLevel(), lenient,
                hard(seed, center));
        terrain.store();
        if (!plan.valid) {
            return plan;
        }
        Holder<Biome> biome = generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(plan.centerX), QuartPos.fromBlock(plan.ground),
                QuartPos.fromBlock(plan.centerZ), random.sampler());
        return lenient || biomes.contains(biome) ? plan : CityPlan.invalid();
    }

    public static boolean shadows(Holder<Structure> structure, ChunkGenerator generator, RegistryAccess registries, RandomState random, long seed,
                                  LevelHeightAccessor heights, ChunkPos pos) {
        if (structure.is(CITY) || structure.value().step() != GenerationStep.Decoration.SURFACE_STRUCTURES) {
            return false;
        }
        return claimed(generator, registries, random, seed, heights, pos.x, pos.z);
    }

    public static boolean intrudes(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed, LevelHeightAccessor heights,
            BoundingBox box) {
        for (int cx = box.minX() >> 4; cx <= box.maxX() >> 4; cx++) {
            for (int cz = box.minZ() >> 4; cz <= box.maxZ() >> 4; cz++) {
                if (claimed(generator, registries, random, seed, heights, cx, cz)) {
                    return true;
                }
            }
        }
        return false;
    }

    private static boolean claimed(ChunkGenerator generator, RegistryAccess registries, RandomState random, long seed, LevelHeightAccessor heights,
            int x, int z) {
        StructureSet set = registries.registryOrThrow(Registries.STRUCTURE_SET).get(SET);
        Structure city = registries.registryOrThrow(Registries.STRUCTURE).get(CITY);
        if (set == null || city == null || !(set.placement() instanceof CityPlacement placement)) {
            return false;
        }
        for (ChunkPos center : placement.centersNear(seed, x, z)) {
            if (Math.abs(center.x - x) <= 32 && Math.abs(center.z - z) <= 32
                    && get(seed, center, generator, random, heights, city.biomes(), registries).claims(x, z)) {
                return true;
            }
        }
        return false;
    }
}
