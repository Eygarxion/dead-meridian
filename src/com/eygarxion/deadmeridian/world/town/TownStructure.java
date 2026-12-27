package com.eygarxion.deadmeridian.world.town;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.world.city.CityPlan;
import com.eygarxion.deadmeridian.world.structure.Distributed;
import com.eygarxion.deadmeridian.world.structure.Distribution;
import com.eygarxion.deadmeridian.world.structure.FlatJigsawStructure;
import com.eygarxion.deadmeridian.world.structure.Seams;
import com.eygarxion.deadmeridian.world.structure.TerrainCache;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.RegistryAccess;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.PiecesContainer;

import java.util.List;
import java.util.Optional;
import java.util.SplittableRandom;

public class TownStructure extends Structure implements Distributed {
    public static final MapCodec<TownStructure> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            settingsCodec(instance),
            Codec.intRange(0, 32).fieldOf("deviation").forGetter(s -> s.rules.deviation()),
            Codec.intRange(0, 48).fieldOf("relief").forGetter(s -> s.rules.relief()),
            Codec.intRange(1, 16).fieldOf("min_lots").forGetter(s -> s.rules.least()),
            Codec.intRange(1, 16).fieldOf("max_lots").forGetter(s -> s.rules.most()),
            TownTheme.CODEC.listOf(1, 64).fieldOf("themes").forGetter(s -> s.themes),
            Distribution.PROFILE_CODEC.optionalFieldOf("distribution").forGetter(s -> s.profile)
    ).apply(instance, TownStructure::new));

    private static final int[][] SIDES = {{52, 0}, {-52, 0}, {0, 52}, {0, -52}, {38, 38}, {-38, 38}, {38, -38}, {-38, -38}};

    private final TownPlan.Rules rules;
    private final List<TownTheme> themes;
    private final Optional<Profile> profile;

    public TownStructure(StructureSettings settings, int deviation, int relief, int least, int most, List<TownTheme> themes,
            Optional<Profile> profile) {
        super(settings);
        this.rules = new TownPlan.Rules(deviation, relief, least, most);
        this.themes = themes;
        this.profile = profile;
    }

    private record Land(ChunkGenerator generator, LevelHeightAccessor heights, RandomState random, boolean exact) implements CityPlan.Terrain {
        @Override
        public int top(int x, int z) {
            return exact ? TerrainCache.exactTop(generator, x, z, heights, random) : TerrainCache.top(generator, x, z, heights, random);
        }

        @Override
        public boolean wet(int x, int z, int top) {
            return (exact ? TerrainCache.exactDry(generator, x, z, heights, random) : TerrainCache.dry(generator, x, z, heights, random))
                    == TerrainCache.WET;
        }
    }

    @Override
    public Optional<Profile> profile() {
        return profile;
    }

    @Override
    public boolean forced() {
        return false;
    }

    @Override
    public boolean siteFits(RegistryAccess registries, ChunkGenerator generator, RandomState random, long seed, LevelHeightAccessor heights, int x,
            int z) {
        return theme(generator, random, heights, seed, x, z) != null
                && TownPlan.create(seed, x, z, new Land(generator, heights, random, false), null, rules) != null
                && !FlatJigsawStructure.terrain(registries, generator, random, seed, heights, biomes()).city(new BoundingBox(x - TownPlan.REACH, 0,
                        z - TownPlan.REACH, x + TownPlan.REACH, 0, z + TownPlan.REACH));
    }

    private TownTheme theme(ChunkGenerator generator, RandomState random, LevelHeightAccessor heights, long seed, int x, int z) {
        Holder<Biome> biome = Distribution.surfaceBiome(generator, random, heights, x, z);
        if (!biomes().contains(biome)) {
            return null;
        }
        Climate climate = Climate.of(biome.value());
        for (int[] side : SIDES) {
            if (Climate.of(Distribution.surfaceBiome(generator, random, heights, x + side[0], z + side[1]).value()) != climate) {
                return null;
            }
        }
        List<TownTheme> open = themes.stream().filter(theme -> theme.climate() == climate).toList();
        int total = open.stream().mapToInt(TownTheme::weight).sum();
        if (total == 0) {
            return null;
        }
        int roll = new SplittableRandom(CityPlan.mix(seed, x, 31, z)).nextInt(total);
        for (TownTheme theme : open) {
            roll -= theme.weight();
            if (roll < 0) {
                return theme;
            }
        }
        return open.get(0);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        Distribution.Admission admission = profile.isPresent() ? Distribution.admit(context, this) : Distribution.Admission.UNMANAGED;
        if (admission.managed() && admission.site() == null) {
            return Optional.empty();
        }
        ChunkPos chunk = context.chunkPos();
        ChunkGenerator generator = context.chunkGenerator();
        LevelHeightAccessor heights = context.heightAccessor();
        RandomState random = context.randomState();
        int x = chunk.getMiddleBlockX();
        int z = chunk.getMiddleBlockZ();
        TownTheme theme = theme(generator, random, heights, context.seed(), x, z);
        if (theme == null) {
            return Optional.empty();
        }
        TownPlan plan = TownPlan.create(context.seed(), x, z, new Land(generator, heights, random, false), new Land(generator, heights, random, true),
                rules);
        if (plan == null) {
            return Optional.empty();
        }
        List<StructurePiece> pieces = TownPieces.build(plan, theme, context.structureTemplateManager());
        return Optional.of(new GenerationStub(new BlockPos(x, plan.ground(), z), builder -> pieces.forEach(builder::addPiece)));
    }

    @Override
    public void afterPlace(WorldGenLevel level, StructureManager structures, ChunkGenerator generator, RandomSource random, BoundingBox chunkBox,
            ChunkPos chunkPos, PiecesContainer pieces) {
        List<StructurePiece> built = pieces.pieces().stream().filter(piece -> !(piece instanceof TownPieces.Edge)).toList();
        Seams.mend(level, chunkBox, built);
        FlatJigsawStructure.dress(level, chunkBox, built);
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.TOWN.get();
    }
}
