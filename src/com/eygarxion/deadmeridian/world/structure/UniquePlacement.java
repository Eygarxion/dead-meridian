package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.mixin.StructureStateAccessor;
import com.eygarxion.deadmeridian.registry.ModStructures;
import com.mojang.logging.LogUtils;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.Vec3i;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadType;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;
import org.slf4j.Logger;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

public class UniquePlacement extends RandomSpreadStructurePlacement {
    public static final MapCodec<UniquePlacement> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Codec.intRange(0, 100000).fieldOf("min_distance").forGetter(p -> p.minDistance),
            Codec.intRange(1, 100000).fieldOf("max_distance").forGetter(p -> p.maxDistance),
            Codec.INT.fieldOf("salt").forGetter(UniquePlacement::salt)
    ).apply(instance, UniquePlacement::new));

    private static final int ATTEMPTS = 1500;
    private static final int BATCH = Crew.WIDTH * 2;
    private static final int REACH = 128;
    private static final int BLOCKED = 1000;
    private static final int NEAR_SPAWN = 300;
    private static final int[][] STRICTNESS = {{10, 3}, {20, 6}};
    private static final int RING_WIDTH = 600;
    private static final int FOOTPRINT = 56;
    private static final int GROUND_STEP = 14;
    private static final int[][] SHIFTS = {{0, 0}, {48, 0}, {-48, 0}, {0, 48}, {0, -48}, {48, 48}, {-48, -48}, {48, -48}, {-48, 48}};
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final int STEP = 32;
    private static final int SURFACE = 72;
    private static final TagKey<Biome> AVOID = TagKey.create(Registries.BIOME, DeadMeridian.id("professor_zone_avoid"));
    private static final TagKey<Biome> DISCOURAGED = TagKey.create(Registries.BIOME, DeadMeridian.id("professor_zone_discouraged"));
    private static final int[][] PROBES = {{0, 0}, {-56, -56}, {56, -56}, {-56, 56}, {56, 56}, {0, -56}, {0, 56}, {-56, 0}, {56, 0}, {-28, -28},
            {28, 28}, {-28, 28}, {28, -28}};

    private final int minDistance;
    private final int maxDistance;
    private final Map<Long, ChunkPos> targets = new ConcurrentHashMap<>();

    public UniquePlacement(int minDistance, int maxDistance, int salt) {
        super(Vec3i.ZERO, FrequencyReductionMethod.DEFAULT, 1.0F, salt, Optional.empty(), 4096, 0, RandomSpreadType.LINEAR);
        this.minDistance = minDistance;
        this.maxDistance = Math.max(maxDistance, minDistance + 1);
    }

    @Override
    public int salt() {
        return super.salt();
    }

    @Override
    protected boolean isPlacementChunk(ChunkGeneratorStructureState state, int x, int z) {
        ChunkPos target = target(state);
        return target.x == x && target.z == z;
    }

    @Override
    public ChunkPos getPotentialStructureChunk(long seed, int x, int z) {
        ChunkPos target = targets.get(seed);
        return target != null ? target : fallback(seed);
    }

    public ChunkPos target(ChunkGeneratorStructureState state) {
        ChunkPos known = targets.get(state.getLevelSeed());
        if (known != null) {
            return known;
        }
        LOGGER.warn("[structures] Professor zone searched before the level was prepared; ground checks skipped");
        return targets.computeIfAbsent(state.getLevelSeed(), s -> search(s, state.randomState(),
                ((StructureStateAccessor) state).deadmeridian$biomeSource(), null));
    }

    public ChunkPos target(long seed, ChunkGenerator generator, RandomState random) {
        return targets.computeIfAbsent(seed, s -> search(s, random, generator.getBiomeSource(), generator));
    }

    public void assign(long seed, ChunkPos chunk) {
        targets.put(seed, chunk);
    }

    public ChunkPos legacyTarget(long seed, Climate.Sampler sampler) {
        RandomSource random = RandomSource.create(seed ^ (long) salt() * 341873128712L);
        ChunkPos first = null;
        for (int i = 0; i < ATTEMPTS; i++) {
            double angle = random.nextDouble() * Math.PI * 2.0;
            double distance = minDistance + random.nextDouble() * (maxDistance - minDistance);
            ChunkPos chunk = new ChunkPos((int) Math.floor(Math.cos(angle) * distance) >> 4, (int) Math.floor(Math.sin(angle) * distance) >> 4);
            if (first == null) {
                first = chunk;
            }
            if (legacySuitable(sampler, chunk.getMiddleBlockX(), chunk.getMiddleBlockZ())) {
                return chunk;
            }
        }
        return first;
    }

    private static boolean legacySuitable(Climate.Sampler sampler, int x, int z) {
        for (int[] probe : PROBES) {
            Climate.TargetPoint point = sampler.sample(QuartPos.fromBlock(x + probe[0]), QuartPos.fromBlock(64), QuartPos.fromBlock(z + probe[1]));
            float continental = Climate.unquantizeCoord(point.continentalness());
            float erosion = Climate.unquantizeCoord(point.erosion());
            float weird = Climate.unquantizeCoord(point.weirdness());
            float ridges = -(Math.abs(Math.abs(weird) - 0.6666667F) - 0.33333334F) * 3.0F;
            if (continental < 0.15F || continental > 0.6F || erosion < 0.25F || ridges < -0.35F || ridges > 0.3F) {
                return false;
            }
        }
        return true;
    }

    private ChunkPos fallback(long seed) {
        RandomSource random = RandomSource.create(seed ^ (long) salt() * 341873128712L);
        double angle = random.nextDouble() * Math.PI * 2.0;
        double distance = minDistance + random.nextDouble() * (maxDistance - minDistance);
        return new ChunkPos((int) Math.floor(Math.cos(angle) * distance) >> 4, (int) Math.floor(Math.sin(angle) * distance) >> 4);
    }

    private ChunkPos search(long seed, RandomState state, BiomeSource biomes, ChunkGenerator generator) {
        LevelHeightAccessor heights = generator == null ? null : LevelHeightAccessor.create(generator.getMinY(), generator.getGenDepth());
        int[][] rings = {{minDistance, maxDistance}, {maxDistance, maxDistance + RING_WIDTH},
                {maxDistance + RING_WIDTH, maxDistance + 2 * RING_WIDTH}, {maxDistance + 2 * RING_WIDTH, maxDistance + 3 * RING_WIDTH},
                {NEAR_SPAWN, minDistance}};
        for (int[] limits : STRICTNESS) {
            for (int[] ring : rings) {
                ChunkPos found = searchRing(seed, ring[0], ring[1], state, biomes, generator, heights, limits[0], limits[1]);
                if (found != null) {
                    return found;
                }
            }
        }
        LOGGER.error("[structures] No land without blocked biomes found for the professor zone; using the closest land to spawn");
        return new ChunkPos(0, 0);
    }

    private ChunkPos searchRing(long seed, int inner, int outer, RandomState state, BiomeSource biomes, ChunkGenerator generator,
            LevelHeightAccessor heights, int rise, int wet) {
        RandomSource random = RandomSource.create(seed ^ (long) salt() * 341873128712L ^ (long) inner * 0x9E3779B97F4A7C15L);
        ChunkPos best = null;
        int bestScore = BLOCKED;
        for (int done = 0; done < ATTEMPTS; done += BATCH) {
            int[][] spots = new int[Math.min(BATCH, ATTEMPTS - done)][];
            for (int i = 0; i < spots.length; i++) {
                double angle = random.nextDouble() * Math.PI * 2.0;
                double distance = inner + random.nextDouble() * (outer - inner);
                spots[i] = new int[]{(int) Math.floor(Math.cos(angle) * distance), (int) Math.floor(Math.sin(angle) * distance)};
            }
            int limit = bestScore;
            List<int[]> results = Crew.map(spots.length, i -> {
                int score = score(state.sampler(), biomes, spots[i][0], spots[i][1], limit);
                if (score >= limit) {
                    return null;
                }
                int[] spot = generator == null ? spots[i] : ground(generator, heights, state, spots[i][0], spots[i][1], rise, wet);
                return spot == null ? null : new int[]{score, spot[0], spot[1]};
            });
            for (int[] result : results) {
                if (result == null || result[0] >= bestScore) {
                    continue;
                }
                ChunkPos chunk = new ChunkPos(result[1] >> 4, result[2] >> 4);
                if (result[0] == 0) {
                    return chunk;
                }
                bestScore = result[0];
                best = chunk;
            }
        }
        return best;
    }

    private static int[] ground(ChunkGenerator generator, LevelHeightAccessor heights, RandomState random, int x, int z, int rise, int wet) {
        for (int[] offset : SHIFTS) {
            if (solid(generator, heights, random, x + offset[0], z + offset[1], rise, wet)
                    && FlatJigsawStructure.roughness(generator, heights, random, x + offset[0], z + offset[1], FOOTPRINT) <= rise + 4) {
                return new int[]{x + offset[0], z + offset[1]};
            }
        }
        return null;
    }

    private static boolean solid(ChunkGenerator generator, LevelHeightAccessor heights, RandomState random, int cx, int cz, int rise, int wet) {
        int low = Integer.MAX_VALUE;
        int high = Integer.MIN_VALUE;
        int water = 0;
        for (int x = cx - FOOTPRINT; x <= cx + FOOTPRINT; x += GROUND_STEP) {
            for (int z = cz - FOOTPRINT; z <= cz + FOOTPRINT; z += GROUND_STEP) {
                int top = TerrainCache.dry(generator, x, z, heights, random);
                if (top == TerrainCache.WET) {
                    if (++water > wet) {
                        return false;
                    }
                    continue;
                }
                low = Math.min(low, top);
                high = Math.max(high, top);
                if (high - low > rise) {
                    return false;
                }
            }
        }
        return true;
    }

    private static int score(Climate.Sampler sampler, BiomeSource biomes, int x, int z, int limit) {
        int score = calm(sampler, x, z) ? 0 : 3;
        for (int dx = -REACH; dx <= REACH; dx += STEP) {
            for (int dz = -REACH; dz <= REACH; dz += STEP) {
                Holder<Biome> biome = biomes.getNoiseBiome(QuartPos.fromBlock(x + dx), QuartPos.fromBlock(SURFACE), QuartPos.fromBlock(z + dz),
                        sampler);
                if (biome.is(AVOID)) {
                    score += BLOCKED;
                } else if (biome.is(DISCOURAGED)) {
                    score += 1;
                }
                if (score >= limit) {
                    return score;
                }
            }
        }
        return score;
    }

    private static boolean calm(Climate.Sampler sampler, int x, int z) {
        for (int[] probe : PROBES) {
            Climate.TargetPoint point = sampler.sample(QuartPos.fromBlock(x + probe[0]), QuartPos.fromBlock(64), QuartPos.fromBlock(z + probe[1]));
            float erosion = Climate.unquantizeCoord(point.erosion());
            float weird = Climate.unquantizeCoord(point.weirdness());
            float ridges = -(Math.abs(Math.abs(weird) - 0.6666667F) - 0.33333334F) * 3.0F;
            if (erosion < 0.25F || ridges < -0.35F || ridges > 0.3F) {
                return false;
            }
        }
        return true;
    }

    @Override
    public StructurePlacementType<?> type() {
        return ModStructures.UNIQUE_PLACEMENT.get();
    }
}
