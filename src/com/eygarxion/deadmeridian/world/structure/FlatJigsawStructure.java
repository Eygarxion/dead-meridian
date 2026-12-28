package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.world.city.CityPlans;
import com.eygarxion.deadmeridian.world.population.PopulationProfile;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import com.mojang.datafixers.util.Either;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.RegistryAccess;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SnowyDirtBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.PiecesContainer;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePiecesBuilder;
import net.minecraft.world.level.levelgen.structure.pools.JigsawPlacement;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;
import net.minecraft.world.level.levelgen.structure.pools.alias.PoolAliasLookup;
import net.minecraft.world.level.levelgen.structure.structures.JigsawStructure;
import net.neoforged.neoforge.common.Tags;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.function.BiPredicate;
import java.util.function.Predicate;

public class FlatJigsawStructure extends Structure implements Distributed {
    public static final MapCodec<FlatJigsawStructure> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            settingsCodec(instance),
            StructureTemplatePool.CODEC.fieldOf("start_pool").forGetter(s -> s.startPool),
            Codec.intRange(0, 20).fieldOf("size").forGetter(s -> s.size),
            Codec.intRange(1, 128).fieldOf("max_distance_from_center").forGetter(s -> s.maxDistance),
            Codec.intRange(0, 16).fieldOf("max_slope").forGetter(s -> s.maxSlope),
            Codec.intRange(-16, 16).optionalFieldOf("floor_offset", 0).forGetter(s -> s.floorOffset),
            Codec.intRange(0, 64).optionalFieldOf("surface_margin", 0).forGetter(s -> s.surfaceMargin),
            Codec.BOOL.optionalFieldOf("forced", false).forGetter(s -> s.forced),
            Distribution.PROFILE_CODEC.optionalFieldOf("distribution").forGetter(s -> s.profile),
            PopulationProfile.CODEC.optionalFieldOf("population").forGetter(s -> s.population),
            Codec.doubleRange(0, 100000).optionalFieldOf("loot_budget", 0.0).forGetter(s -> s.lootBudget)
    ).apply(instance, FlatJigsawStructure::new));

    private static final int COARSE_STEP = 16;
    private static final int WIDE_STEP = 32;
    private static final int WIDE_SPAN = 192;
    private static final int FINE_STEP = 8;
    private static final int PROBE = 24;
    private static final int REFERENCE_REACH = 128;
    private static final int RING = 10;
    private static final int LAX = 40;
    private static final int CONFIRM_SLACK = 4;

    private final Holder<StructureTemplatePool> startPool;
    private final int size;
    private final int maxDistance;
    private static final int[][] CANDIDATES = {{0, 0}, {40, 0}, {-40, 0}, {0, 40}, {0, -40}, {40, 40}, {-40, -40}, {40, -40}, {-40, 40}};
    private final int maxSlope;
    private static final ThreadLocal<Integer> EASE = ThreadLocal.withInitial(() -> 0);

    public static void ease(int extra) {
        EASE.set(extra);
    }

    private static final int FEATHER = 12;
    private static final int SHORE = 5;
    public static final int SOAK = 100;
    public static final int FORCE = 1000;
    private static final int SETTLE_TRIES = 6;
    private static final int OVERHANG_MIN = 8;
    private final int floorOffset;
    private final int surfaceMargin;
    private final boolean forced;
    private final Optional<Profile> profile;
    private final Optional<PopulationProfile> population;
    private final double lootBudget;

    public FlatJigsawStructure(StructureSettings settings, Holder<StructureTemplatePool> startPool, int size, int maxDistance, int maxSlope,
            int floorOffset, int surfaceMargin, boolean forced, Optional<Profile> profile, Optional<PopulationProfile> population,
            double lootBudget) {
        super(settings);
        this.startPool = startPool;
        this.size = size;
        this.maxDistance = maxDistance;
        this.maxSlope = maxSlope;
        this.floorOffset = floorOffset;
        this.surfaceMargin = surfaceMargin;
        this.forced = forced;
        this.profile = profile;
        this.population = population;
        this.lootBudget = lootBudget;
    }

    public double lootBudget() {
        return lootBudget;
    }

    public Optional<PopulationProfile> population() {
        return population;
    }

    @Override
    public Optional<Profile> profile() {
        return profile;
    }

    @Override
    public Optional<GenerationStub> findValidGenerationPoint(GenerationContext context) {
        if (!forced && profile.isPresent()) {
            Distribution.Admission admission = Distribution.admit(context, this);
            if (admission.managed() && admission.site() != null && admission.layout().ease(admission.site()) >= FORCE) {
                ChunkPos chunk = context.chunkPos();
                return forcedPoint(context, context.chunkGenerator(), context.heightAccessor(), context.randomState(), chunk.getMiddleBlockX(),
                        chunk.getMiddleBlockZ());
            }
        }
        return super.findValidGenerationPoint(context);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        ChunkPos chunk = context.chunkPos();
        ChunkGenerator generator = context.chunkGenerator();
        LevelHeightAccessor heights = context.heightAccessor();
        RandomState randomState = context.randomState();
        int centerX = chunk.getMiddleBlockX();
        int centerZ = chunk.getMiddleBlockZ();
        if (forced) {
            return forcedPoint(context, generator, heights, randomState, centerX, centerZ);
        }
        Distribution.Admission admission = profile.isPresent() ? Distribution.admit(context, this) : Distribution.Admission.UNMANAGED;
        if (admission.managed() && admission.site() == null) {
            return Optional.empty();
        }
        ease(admission.managed() ? admission.layout().ease(admission.site()) : 0);
        try {
            Ground terrain = terrain(context.registryAccess(), generator, randomState, context.seed(), heights, biomes());
            for (int[] offset : CANDIDATES) {
                Optional<GenerationStub> stub = attempt(context, terrain, centerX + offset[0], centerZ + offset[1], admission);
                if (stub.isPresent()) {
                    return stub;
                }
            }
        } finally {
            ease(0);
        }
        return Optional.empty();
    }

    @Override
    public boolean siteFits(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed, LevelHeightAccessor heights, int x,
            int z) {
        return groundFits(terrain(registries, generator, random, seed, heights, biomes()), x, z);
    }

    public boolean groundFits(Ground terrain, int x, int z) {
        Profile p = profile.orElseThrow();
        int half = p.surfaceExtent() + surfaceMargin;
        for (int[] offset : CANDIDATES) {
            if (p.surfaceExtent() + Math.max(Math.abs(offset[0]), Math.abs(offset[1])) > REFERENCE_REACH) {
                continue;
            }
            int cx = x + offset[0];
            int cz = z + offset[1];
            if (terrain.biomeAt(cx, cz)
                    && level(terrain, new BoundingBox(cx - half, 0, cz - half, cx + half, 0, cz + half), false, WIDE_STEP) != TerrainCache.WET
                    && !terrain.city(new BoundingBox(cx - p.extent(), 0, cz - p.extent(), cx + p.extent(), 0, cz + p.extent()))) {
                return true;
            }
        }
        return false;
    }

    public record Ground(ChunkGenerator generator, LevelHeightAccessor heights, RandomState random, Predicate<BoundingBox> cityTest,
                                        BiPredicate<Integer, Integer> biomeTest) {
        int dry(int x, int z) {
            return TerrainCache.dry(generator, x, z, heights, random);
        }

        int top(int x, int z) {
            return TerrainCache.top(generator, x, z, heights, random);
        }

        public boolean city(BoundingBox box) {
            return cityTest.test(box);
        }

        boolean biomeAt(int x, int z) {
            return biomeTest.test(x, z);
        }
    }

    private static int sample(Ground terrain, int x, int z) {
        int top = terrain.dry(x, z);
        return top == TerrainCache.WET && EASE.get() >= SOAK ? Math.max(terrain.top(x, z), terrain.generator().getSeaLevel()) : top;
    }

    private int probe(Ground terrain, int centerX, int centerZ) {
        int surface = sample(terrain, centerX, centerZ);
        if (surface == TerrainCache.WET) {
            return TerrainCache.WET;
        }
        int low = surface;
        int high = surface;
        for (int dx = -PROBE; dx <= PROBE; dx += PROBE) {
            for (int dz = -PROBE; dz <= PROBE; dz += PROBE) {
                int top = sample(terrain, centerX + dx, centerZ + dz);
                if (top == TerrainCache.WET) {
                    return TerrainCache.WET;
                }
                low = Math.min(low, top);
                high = Math.max(high, top);
                if (high - low > maxSlope + 2 + EASE.get()) {
                    return TerrainCache.WET;
                }
            }
        }
        return surface;
    }

    private int level(Ground terrain, BoundingBox box, boolean fine) {
        return level(terrain, box, fine, box.getXSpan() >= WIDE_SPAN ? WIDE_STEP : COARSE_STEP);
    }

    private int level(Ground terrain, BoundingBox box, boolean fine, int coarse) {
        int[] range = {Integer.MAX_VALUE, Integer.MIN_VALUE};
        if (!scan(terrain, box, coarse, true, range) || fine && !scan(terrain, box, FINE_STEP, false, range)) {
            return TerrainCache.WET;
        }
        int base = (range[0] + range[1] + 1) / 2;
        int tolerance = profile.map(Profile::ringTolerance).orElse(6) + EASE.get();
        BoundingBox ring = box.inflatedBy(RING);
        for (int x = align(ring.minX(), coarse); x <= ring.maxX() + coarse - 1; x += coarse) {
            for (int z = align(ring.minZ(), coarse); z <= ring.maxZ() + coarse - 1; z += coarse) {
                if (box.isInside(x, box.minY(), z)) {
                    continue;
                }
                if (Math.abs(terrain.top(x, z) - base) > tolerance) {
                    return TerrainCache.WET;
                }
            }
        }
        return base;
    }

    private Optional<GenerationStub> attempt(GenerationContext context, Ground terrain, int centerX, int centerZ, Distribution.Admission admission) {
        if (!context.validBiome().test(Distribution.surfaceBiome(terrain.generator(), terrain.random(), terrain.heights(), centerX, centerZ))) {
            return Optional.empty();
        }
        int surface = probe(terrain, centerX, centerZ);
        if (surface == TerrainCache.WET) {
            return Optional.empty();
        }
        BlockPos start = new BlockPos(centerX, surface, centerZ);
        Optional<GenerationStub> stub = JigsawPlacement.addPieces(context, startPool, Optional.empty(), size, start, false, Optional.empty(),
                maxDistance, PoolAliasLookup.EMPTY, JigsawStructure.DEFAULT_DIMENSION_PADDING, JigsawStructure.DEFAULT_LIQUID_SETTINGS);
        if (stub.isEmpty()) {
            return Optional.empty();
        }
        StructurePiecesBuilder builder = stub.get().getPiecesBuilder();
        BlockPos origin = stub.get().position();
        if (admission.managed()) {
            BoundingBox whole = builder.getBoundingBox();
            int shiftX = centerX - (whole.minX() + whole.maxX()) / 2;
            int shiftZ = centerZ - (whole.minZ() + whole.maxZ()) / 2;
            for (StructurePiece piece : builder.build().pieces()) {
                piece.move(shiftX, 0, shiftZ);
            }
            origin = origin.offset(shiftX, 0, shiftZ);
            if (!Distribution.fits(admission, builder.getBoundingBox())) {
                return Optional.empty();
            }
        }
        BoundingBox reach = builder.getBoundingBox();
        ChunkPos home = context.chunkPos();
        if (reach.minX() < home.getMinBlockX() - REFERENCE_REACH || reach.maxX() > home.getMaxBlockX() + REFERENCE_REACH
                || reach.minZ() < home.getMinBlockZ() - REFERENCE_REACH || reach.maxZ() > home.getMaxBlockZ() + REFERENCE_REACH) {
            return Optional.empty();
        }
        if (terrain.city(builder.getBoundingBox())) {
            return Optional.empty();
        }
        BoundingBox box = surfaceMargin > 0 ? builder.build().pieces().get(0).getBoundingBox().inflatedBy(surfaceMargin) : builder.getBoundingBox();
        if (surfaceMargin == 0 && profile.isPresent()) {
            int half = profile.get().surfaceExtent();
            int midX = (box.minX() + box.maxX()) / 2;
            int midZ = (box.minZ() + box.maxZ()) / 2;
            box = new BoundingBox(Math.max(box.minX(), midX - half), box.minY(), Math.max(box.minZ(), midZ - half),
                    Math.min(box.maxX(), midX + half), box.maxY(), Math.min(box.maxZ(), midZ + half));
        }
        int base = level(terrain, box, true);
        if (base == TerrainCache.WET) {
            return Optional.empty();
        }
        base = confirm(terrain, box);
        if (base == TerrainCache.WET) {
            return Optional.empty();
        }
        builder.offsetPiecesVertically(base + floorOffset - surface);
        return Optional.of(new GenerationStub(origin.atY(base + floorOffset), Either.right(builder)));
    }

    private int confirm(Ground terrain, BoundingBox box) {
        int[] tops = new int[9];
        int[] all = new int[13];
        int wet = 0;
        for (int i = 0; i < tops.length; i++) {
            int x = box.minX() + box.getXSpan() * (1 + 2 * (i % 3)) / 6;
            int z = box.minZ() + box.getZSpan() * (1 + 2 * (i / 3)) / 6;
            int top = TerrainCache.exactDry(terrain.generator(), x, z, terrain.heights(), terrain.random());
            if (top == TerrainCache.WET) {
                wet++;
                top = terrain.generator().getSeaLevel();
            }
            tops[i] = top;
            all[i] = top;
        }
        Arrays.sort(tops);
        boolean lax = EASE.get() >= LAX;
        if (!lax && (wet > 1 || tops[7] - tops[1] > maxSlope + CONFIRM_SLACK + EASE.get())) {
            return TerrainCache.WET;
        }
        BoundingBox ring = box.inflatedBy(RING);
        int midX = (box.minX() + box.maxX()) / 2;
        int midZ = (box.minZ() + box.maxZ()) / 2;
        int[][] edges = {{ring.minX(), midZ}, {ring.maxX(), midZ}, {midX, ring.minZ()}, {midX, ring.maxZ()}};
        for (int i = 0; i < edges.length; i++) {
            all[tops.length + i] = Math.max(terrain.generator().getSeaLevel(),
                    TerrainCache.exactTop(terrain.generator(), edges[i][0], edges[i][1], terrain.heights(), terrain.random()));
        }
        Arrays.sort(all);
        return (all[4] + all[6] + all[8] + 1) / 3;
    }

    public static Ground terrain(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed,
                                                LevelHeightAccessor heights, HolderSet<Biome> biomes) {
        return new Ground(generator, heights, random, box -> CityPlans.intrudes(registries, generator, random, seed, heights, box),
                (x, z) -> biomes.contains(Distribution.surfaceBiome(generator, random, heights, x, z)));
    }

    public static int[] settle(ChunkGenerator generator, LevelHeightAccessor heights, RandomState randomState, int centerX, int centerZ, int halfX,
            int halfZ) {
        int bestX = centerX;
        int bestZ = centerZ;
        long bestScore = Long.MAX_VALUE;
        List<long[]> ranked = new ArrayList<>();
        Set<Long> columns = new LinkedHashSet<>();
        for (int ox = -64; ox <= 64; ox += 16) {
            for (int oz = -64; oz <= 64; oz += 16) {
                for (int x = centerX + ox - halfX - 8; x <= centerX + ox + halfX + 8; x += 12) {
                    for (int z = centerZ + oz - halfZ - 8; z <= centerZ + oz + halfZ + 8; z += 12) {
                        columns.add(ChunkPos.asLong(x, z));
                    }
                }
            }
        }
        long[] spots = columns.stream().mapToLong(Long::longValue).toArray();
        Crew.each(spots.length, i -> TerrainCache.top(generator, ChunkPos.getX(spots[i]), ChunkPos.getZ(spots[i]), heights, randomState));
        for (int ox = -64; ox <= 64; ox += 16) {
            for (int oz = -64; oz <= 64; oz += 16) {
                int cx = centerX + ox;
                int cz = centerZ + oz;
                int wet = 0;
                int low = Integer.MAX_VALUE;
                int high = Integer.MIN_VALUE;
                for (int x = cx - halfX - 8; x <= cx + halfX + 8; x += 12) {
                    for (int z = cz - halfZ - 8; z <= cz + halfZ + 8; z += 12) {
                        int top = TerrainCache.dry(generator, x, z, heights, randomState);
                        if (top == TerrainCache.WET) {
                            wet++;
                            continue;
                        }
                        low = Math.min(low, top);
                        high = Math.max(high, top);
                    }
                }
                long score = wet * 1000L + (high >= low ? high - low : 500) * 10L + (Math.abs(ox) + Math.abs(oz)) / 16;
                ranked.add(new long[]{score, cx, cz});
            }
        }
        ranked.sort(Comparator.comparingLong(a -> a[0]));
        for (long[] spot : ranked.subList(0, SETTLE_TRIES)) {
            int rough = roughness(generator, heights, randomState, (int) spot[1], (int) spot[2], Math.max(halfX, halfZ));
            if (rough < bestScore) {
                bestScore = rough;
                bestX = (int) spot[1];
                bestZ = (int) spot[2];
            }
        }
        return new int[]{bestX, bestZ};
    }

    public static int roughness(ChunkGenerator generator, LevelHeightAccessor heights, RandomState random, int centerX, int centerZ, int half) {
        int[] tops = new int[25];
        Crew.each(tops.length, i -> tops[i] = TerrainCache.exactDry(generator, centerX + (i % 5 - 2) * half / 2, centerZ + (i / 5 - 2) * half / 2,
                heights, random));
        int wet = 0;
        for (int i = 0; i < tops.length; i++) {
            if (tops[i] == TerrainCache.WET) {
                wet++;
                tops[i] = generator.getSeaLevel();
            }
        }
        Arrays.sort(tops);
        return wet * 4 + tops[23] - tops[1];
    }

    @Override
    public boolean forced() {
        return forced;
    }

    public int floorOffset() {
        return floorOffset;
    }

    private Optional<GenerationStub> forcedPoint(GenerationContext context, ChunkGenerator generator, LevelHeightAccessor heights,
            RandomState randomState, int centerX, int centerZ) {
        int surface = Math.max(generator.getSeaLevel() + 1, generator.getFirstOccupiedHeight(centerX, centerZ, Heightmap.Types.WORLD_SURFACE_WG,
                heights, randomState));
        BlockPos start = new BlockPos(centerX, surface, centerZ);
        Optional<GenerationStub> stub = JigsawPlacement.addPieces(context, startPool, Optional.empty(), size, start, false, Optional.empty(),
                maxDistance, PoolAliasLookup.EMPTY, JigsawStructure.DEFAULT_DIMENSION_PADDING, JigsawStructure.DEFAULT_LIQUID_SETTINGS);
        if (stub.isEmpty()) {
            return Optional.empty();
        }
        StructurePiecesBuilder builder = stub.get().getPiecesBuilder();
        BoundingBox first = builder.getBoundingBox();
        int halfX = first.getXSpan() / 2;
        int halfZ = first.getZSpan() / 2;
        int[] best = settle(generator, heights, randomState, centerX, centerZ, halfX, halfZ);
        int bestX = best[0];
        int bestZ = best[1];
        int shiftX = bestX - first.getCenter().getX();
        int shiftZ = bestZ - first.getCenter().getZ();
        for (StructurePiece piece : builder.build().pieces()) {
            piece.move(shiftX, 0, shiftZ);
        }
        BoundingBox box = builder.getBoundingBox();
        List<Integer> samples = new ArrayList<>();
        for (int x = box.minX(); x <= box.maxX(); x += COARSE_STEP) {
            for (int z = box.minZ(); z <= box.maxZ(); z += COARSE_STEP) {
                int top = TerrainCache.exactDry(generator, x, z, heights, randomState);
                if (top != TerrainCache.WET) {
                    samples.add(top - 1);
                }
            }
        }
        if (samples.isEmpty()) {
            samples.add(generator.getSeaLevel());
        }
        Collections.sort(samples);
        int base = samples.get(samples.size() / 2);
        builder.offsetPiecesVertically(base + floorOffset - surface);
        return Optional.of(new GenerationStub(new BlockPos(bestX, base + floorOffset, bestZ), Either.right(builder)));
    }

    private boolean scan(Ground terrain, BoundingBox box, int step, boolean dry, int[] range) {
        for (int x = align(box.minX(), step); x <= box.maxX() + step - 1; x += step) {
            for (int z = align(box.minZ(), step); z <= box.maxZ() + step - 1; z += step) {
                int top = dry ? sample(terrain, x, z) : terrain.top(x, z);
                if (top == TerrainCache.WET) {
                    return false;
                }
                range[0] = Math.min(range[0], top);
                range[1] = Math.max(range[1], top);
                if (range[1] - range[0] > maxSlope + EASE.get()) {
                    return false;
                }
            }
        }
        return true;
    }

    private static int align(int value, int step) {
        return Math.floorDiv(value, step) * step;
    }

    @Override
    public void afterPlace(WorldGenLevel level, StructureManager structures, ChunkGenerator generator,
                           RandomSource random, BoundingBox chunkBox, ChunkPos chunkPos,
                           PiecesContainer pieces) {
        if (pieces.pieces().isEmpty()) {
            return;
        }
        Seams.mend(level, chunkBox, pieces.pieces());
        Openings.seal(level, chunkBox, pieces);
        int ground = ground(pieces.pieces());
        List<BoundingBox> foot = foot(pieces.pieces(), ground);
        StructurePiece first = pieces.pieces().get(0);
        boolean blob = blob();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int x = chunkBox.minX(); x <= chunkBox.maxX(); x++) {
            for (int z = chunkBox.minZ(); z <= chunkBox.maxZ(); z++) {
                int d = distance(first, foot, blob, x, z);
                if (d == 0) {
                    int roof = blob ? first.getBoundingBox().maxY() : roof(pieces.pieces(), x, z);
                    if (blob || roof - ground >= OVERHANG_MIN) {
                        for (int y = level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x, z) + 1; y > roof; y--) {
                            BlockState above = level.getBlockState(pos.set(x, y, z));
                            if (!above.isAir() && !tree(above)) {
                                level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
                            }
                        }
                    }
                }
                if (d == 0 || d > (blob ? HatcheryMask.REACH : FEATHER)) {
                    continue;
                }
                int top = soil(level, pos, x, z);
                int low = ground - d;
                int high = ground + d;
                if (top < low) {
                    BlockState surface = level.getBlockState(pos.set(x, top, z));
                    if (!level.getFluidState(pos.set(x, top + 1, z)).isEmpty()) {
                        continue;
                    }
                    BlockState cap = cap(surface);
                    boolean snowy = level.getBlockState(pos.set(x, top + 1, z)).is(Blocks.SNOW);
                    BlockState fill = surface.is(BlockTags.SAND) ? Blocks.SANDSTONE.defaultBlockState()
                            : Blocks.DIRT.defaultBlockState();
                    if (top >= 0 && level.getBlockState(pos.set(x, top, z)).is(Blocks.GRASS_BLOCK)) {
                        level.setBlock(pos, Blocks.DIRT.defaultBlockState(), 2);
                    }
                    for (int y = top + 1; y <= low; y++) {
                        level.setBlock(pos.set(x, y, z), y == low ? cap : fill, 2);
                    }
                    if (snowy) {
                        level.setBlock(pos.set(x, low + 1, z), Blocks.SNOW.defaultBlockState(), 2);
                    }
                } else if (top > high) {
                    BlockState surface = level.getBlockState(pos.set(x, top, z));
                    BlockState cap = cap(surface);
                    boolean snowy = level.getBlockState(pos.set(x, top + 1, z)).is(Blocks.SNOW);
                    for (int y = blob ? Math.max(top + 8, level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x, z)) : top + 8; y > high; y--) {
                        BlockState above = level.getBlockState(pos.set(x, y, z));
                        if (y <= top || !above.isAir() && !tree(above)) {
                            level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2);
                        }
                    }
                    BlockState exposed = level.getBlockState(pos.set(x, high, z));
                    if (exposed.is(BlockTags.DIRT) || exposed.is(BlockTags.BASE_STONE_OVERWORLD)) {
                        level.setBlock(pos, cap, 2);
                        if (snowy) {
                            level.setBlock(pos.set(x, high + 1, z), Blocks.SNOW.defaultBlockState(), 2);
                        }
                    }
                }
            }
        }
        shore(level, chunkBox, pieces.pieces(), ground);
        dress(level, chunkBox, pieces.pieces());
    }

    public boolean levels(List<StructurePiece> pieces, BlockPos pos) {
        int ground = ground(pieces);
        int x = pos.getX();
        int z = pos.getZ();
        for (StructurePiece piece : pieces) {
            if (piece.getBoundingBox().maxY() >= ground && away(piece.getBoundingBox(), x, z) <= Clearings.CROWN) {
                return true;
            }
        }
        boolean blob = blob();
        int d = distance(pieces.get(0), foot(pieces, ground), blob, x, z);
        return d <= (blob ? HatcheryMask.REACH : FEATHER) && Math.abs(pos.getY() - 1 - ground) > d;
    }

    private int ground(List<StructurePiece> pieces) {
        return pieces.get(0).getBoundingBox().minY() + 1 - floorOffset;
    }

    private boolean blob() {
        return profile.map(p -> p.family().equals("hatchery")).orElse(false);
    }

    private static List<BoundingBox> foot(List<StructurePiece> pieces, int ground) {
        List<BoundingBox> foot = new ArrayList<>();
        for (StructurePiece piece : pieces) {
            BoundingBox box = piece.getBoundingBox();
            if (box.minY() <= ground && box.maxY() >= ground) {
                foot.add(box);
            }
        }
        return foot;
    }

    private static int roof(List<StructurePiece> pieces, int x, int z) {
        int roof = Integer.MIN_VALUE;
        for (StructurePiece piece : pieces) {
            if (away(piece.getBoundingBox(), x, z) == 0) {
                roof = Math.max(roof, piece.getBoundingBox().maxY());
            }
        }
        return roof;
    }

    private static int away(BoundingBox box, int x, int z) {
        int dx = Math.max(0, Math.max(box.minX() - x, x - box.maxX()));
        int dz = Math.max(0, Math.max(box.minZ() - z, z - box.maxZ()));
        return Math.max(dx, dz);
    }

    private static int distance(StructurePiece first, List<BoundingBox> foot, boolean blob, int x, int z) {
        int d = Integer.MAX_VALUE;
        if (!blob) {
            for (BoundingBox box : foot) {
                d = Math.min(d, away(box, x, z));
            }
            return d;
        }
        int a = x - (first.getBoundingBox().minX() + first.getBoundingBox().maxX()) / 2;
        int b = z - (first.getBoundingBox().minZ() + first.getBoundingBox().maxZ()) / 2;
        int tx = switch (first.getRotation()) {
            case CLOCKWISE_90 -> b;
            case COUNTERCLOCKWISE_90 -> -b;
            case CLOCKWISE_180 -> -a;
            default -> a;
        };
        int tz = switch (first.getRotation()) {
            case CLOCKWISE_90 -> -a;
            case COUNTERCLOCKWISE_90 -> a;
            case CLOCKWISE_180 -> -b;
            default -> b;
        };
        d = HatcheryMask.distance(HatcheryMask.CENTER + tx, HatcheryMask.CENTER + tz);
        return d == 0 || d == Integer.MAX_VALUE ? d : Math.max(1, (d + wobble(x, z) + 1) / 2);
    }

    private static int soil(WorldGenLevel level, BlockPos.MutableBlockPos pos, int x, int z) {
        int top = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, x, z) - 1;
        while (top > level.getMinBuildHeight()) {
            BlockState state = level.getBlockState(pos.set(x, top, z));
            if (state.blocksMotion() && !tree(state)) {
                break;
            }
            top--;
        }
        return top;
    }

    private static boolean tree(BlockState state) {
        return state.is(BlockTags.LEAVES) || state.is(BlockTags.LOGS);
    }

    private static void shore(WorldGenLevel level, BoundingBox chunkBox, List<StructurePiece> pieces, int ground) {
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (StructurePiece piece : pieces) {
            BoundingBox box = piece.getBoundingBox();
            if (box.minY() != ground || !box.intersects(chunkBox)) {
                continue;
            }
            for (int x = Math.max(box.minX(), chunkBox.minX()); x <= Math.min(box.maxX(), chunkBox.maxX()); x++) {
                for (int z = Math.max(box.minZ(), chunkBox.minZ()); z <= Math.min(box.maxZ(), chunkBox.maxZ()); z++) {
                    BlockState floor = level.getBlockState(pos.set(x, ground, z));
                    if (!floor.blocksMotion()) {
                        continue;
                    }
                    BlockState fill = floor.is(BlockTags.SAND) ? Blocks.SANDSTONE.defaultBlockState()
                            : Blocks.DIRT.defaultBlockState();
                    for (int y = ground - 1; y >= ground - SHORE; y--) {
                        if (level.getBlockState(pos.set(x, y, z)).blocksMotion() || taken(pieces, piece, pos)) {
                            break;
                        }
                        level.setBlock(pos, fill, 2);
                    }
                }
            }
        }
    }

    private static boolean taken(List<StructurePiece> pieces, StructurePiece self, BlockPos pos) {
        for (StructurePiece piece : pieces) {
            if (piece != self && piece.getBoundingBox().isInside(pos)) {
                return true;
            }
        }
        return false;
    }

    public static void dress(WorldGenLevel level, BoundingBox chunkBox, List<StructurePiece> pieces) {
        int minY = Integer.MAX_VALUE;
        int maxY = Integer.MIN_VALUE;
        for (StructurePiece piece : pieces) {
            if (piece.getBoundingBox().intersects(chunkBox)) {
                minY = Math.min(minY, piece.getBoundingBox().minY());
                maxY = Math.max(maxY, piece.getBoundingBox().maxY());
            }
        }
        if (minY > maxY) {
            return;
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        BlockPos.MutableBlockPos above = new BlockPos.MutableBlockPos();
        for (int x = chunkBox.minX(); x <= chunkBox.maxX(); x++) {
            for (int z = chunkBox.minZ(); z <= chunkBox.maxZ(); z++) {
                int top = Math.min(maxY, level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x, z));
                Holder<Biome> biome = level.getBiome(pos.set(x, top, z));
                boolean badlands = biome.is(Tags.Biomes.IS_BADLANDS);
                boolean sandy = badlands || biome.is(Tags.Biomes.IS_DESERT) || biome.is(Tags.Biomes.IS_BEACH)
                        || biome.is(Tags.Biomes.IS_SANDY);
                boolean snowy = !sandy && (biome.is(Tags.Biomes.IS_SNOWY) || biome.is(Tags.Biomes.IS_ICY));
                if (!sandy && !snowy) {
                    continue;
                }
                for (int y = minY; y <= top; y++) {
                    BlockState state = level.getBlockState(pos.set(x, y, z));
                    if (state.is(Blocks.GRASS_BLOCK)) {
                        if (sandy) {
                            level.setBlock(pos, (badlands ? Blocks.RED_SAND : Blocks.SAND).defaultBlockState(), 2);
                        } else if (level.getBlockState(above.set(x, y + 1, z)).isAir() && level.canSeeSkyFromBelowWater(above)) {
                            level.setBlock(pos, state.setValue(SnowyDirtBlock.SNOWY, true), 2);
                            level.setBlock(above, Blocks.SNOW.defaultBlockState(), 2);
                        }
                    } else if (sandy && (state.is(Blocks.SHORT_GRASS) || state.is(Blocks.TALL_GRASS)
                            || state.is(Blocks.FERN) || state.is(Blocks.LARGE_FERN)
                            || state.is(BlockTags.FLOWERS))) {
                        boolean bush = state.is(Blocks.SHORT_GRASS) && Math.floorMod(x * 31 + z * 17, 5) == 0;
                        level.setBlock(pos, (bush ? Blocks.DEAD_BUSH : Blocks.AIR).defaultBlockState(), 2);
                    }
                }
            }
        }
    }

    private static BlockState cap(BlockState surface) {
        if (surface.is(BlockTags.SAND) || surface.is(Blocks.SNOW_BLOCK)
                || surface.is(Blocks.PODZOL) || surface.is(Blocks.COARSE_DIRT)
                || surface.is(Blocks.MYCELIUM) || surface.is(Blocks.GRAVEL)) {
            return surface.getBlock().defaultBlockState();
        }
        return Blocks.GRASS_BLOCK.defaultBlockState();
    }

    private static int wobble(int x, int z) {
        int cellX = Math.floorDiv(x, 6);
        int cellZ = Math.floorDiv(z, 6);
        double fx = Math.floorMod(x, 6) / 6.0;
        double fz = Math.floorMod(z, 6) / 6.0;
        double top = corner(cellX, cellZ) * (1 - fx) + corner(cellX + 1, cellZ) * fx;
        double bottom = corner(cellX, cellZ + 1) * (1 - fx) + corner(cellX + 1, cellZ + 1) * fx;
        return (int) Math.round((top * (1 - fz) + bottom * fz) * 6.0 - 3.0);
    }

    private static double corner(int x, int z) {
        long h = x * 341873128712L ^ z * 132897987541L;
        h = (h ^ h >>> 29) * 0x9E3779B97F4A7C15L;
        return (h >>> 40 & 1023) / 1023.0;
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.FLAT_JIGSAW.get();
    }
}
