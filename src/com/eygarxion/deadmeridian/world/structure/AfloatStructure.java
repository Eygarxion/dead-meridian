package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.world.structure.layout.Profile;
import com.mojang.datafixers.util.Either;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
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
import net.minecraft.world.level.levelgen.structure.templatesystem.LiquidSettings;

import java.util.Optional;
import java.util.function.Predicate;

public class AfloatStructure extends Structure implements Distributed {
    public static final MapCodec<AfloatStructure> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            settingsCodec(instance),
            StructureTemplatePool.CODEC.fieldOf("start_pool").forGetter(s -> s.startPool),
            Codec.intRange(0, 48).fieldOf("draft").forGetter(s -> s.draft),
            Codec.intRange(0, 256).fieldOf("clearance").forGetter(s -> s.clearance),
            Codec.intRange(0, 64).fieldOf("min_depth").forGetter(s -> s.minDepth),
            BuiltInRegistries.BLOCK.byNameCodec().optionalFieldOf("pillar").forGetter(s -> s.pillar),
            Distribution.PROFILE_CODEC.optionalFieldOf("distribution").forGetter(s -> s.profile)
    ).apply(instance, AfloatStructure::new));

    private static final int MAX_PILLAR = 128;

    private final Holder<StructureTemplatePool> startPool;
    private final int draft;
    private final int clearance;
    private final int minDepth;
    private final Optional<Block> pillar;
    private final Optional<Profile> profile;

    public AfloatStructure(StructureSettings settings, Holder<StructureTemplatePool> startPool, int draft, int clearance, int minDepth,
            Optional<Block> pillar, Optional<Profile> profile) {
        super(settings);
        this.startPool = startPool;
        this.draft = draft;
        this.clearance = clearance;
        this.minDepth = minDepth;
        this.pillar = pillar;
        this.profile = profile;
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
        return water(generator, random, heights, x, z, holder -> biomes().contains(holder));
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        ChunkPos chunk = context.chunkPos();
        ChunkGenerator generator = context.chunkGenerator();
        Distribution.Admission admission = profile.isPresent() ? Distribution.admit(context, this) : Distribution.Admission.UNMANAGED;
        if (admission.managed() && admission.site() == null) {
            return Optional.empty();
        }
        int x = chunk.getMiddleBlockX();
        int z = chunk.getMiddleBlockZ();
        int sea = generator.getSeaLevel();
        if (!water(generator, context.randomState(), context.heightAccessor(), x, z, context.validBiome())) {
            return Optional.empty();
        }
        Optional<GenerationStub> stub = JigsawPlacement.addPieces(context, startPool, Optional.empty(), 1, new BlockPos(x, sea, z), false,
                Optional.empty(), 128, PoolAliasLookup.EMPTY, JigsawStructure.DEFAULT_DIMENSION_PADDING, LiquidSettings.IGNORE_WATERLOGGING);
        if (stub.isEmpty()) {
            return Optional.empty();
        }
        StructurePiecesBuilder builder = stub.get().getPiecesBuilder();
        BoundingBox whole = builder.getBoundingBox();
        int shiftX = x - (whole.minX() + whole.maxX()) / 2;
        int shiftZ = z - (whole.minZ() + whole.maxZ()) / 2;
        for (StructurePiece piece : builder.build().pieces()) {
            piece.move(shiftX, 0, shiftZ);
        }
        if (admission.managed() && !Distribution.fits(admission, builder.getBoundingBox())) {
            return Optional.empty();
        }
        int base = sea - draft;
        builder.offsetPiecesVertically(base - builder.getBoundingBox().minY());
        return Optional.of(new GenerationStub(new BlockPos(x, base, z), Either.right(builder)));
    }

    private boolean water(ChunkGenerator generator, RandomState random, LevelHeightAccessor heights, int x, int z, Predicate<Holder<Biome>> biome) {
        int sea = generator.getSeaLevel();
        int step = Math.max(16, clearance / 2);
        for (int dx = -clearance; dx <= clearance; dx += step) {
            for (int dz = -clearance; dz <= clearance; dz += step) {
                int px = x + dx;
                int pz = z + dz;
                if (!biome.test(generator.getBiomeSource().getNoiseBiome(QuartPos.fromBlock(px), QuartPos.fromBlock(sea), QuartPos.fromBlock(pz),
                        random.sampler())) || generator.getFirstOccupiedHeight(px, pz, Heightmap.Types.OCEAN_FLOOR_WG, heights, random) > sea - 1
                                - minDepth) {
                    return false;
                }
            }
        }
        return true;
    }

    @Override
    public void afterPlace(WorldGenLevel level, StructureManager manager, ChunkGenerator generator, RandomSource random, BoundingBox box,
            ChunkPos chunk, PiecesContainer pieces) {
        if (pillar.isEmpty()) {
            return;
        }
        BoundingBox whole = pieces.calculateBoundingBox();
        BlockState state = pillar.get().defaultBlockState();
        if (state.hasProperty(BlockStateProperties.WATERLOGGED)) {
            state = state.setValue(BlockStateProperties.WATERLOGGED, true);
        }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int floor = Math.max(level.getMinBuildHeight(), whole.minY() - MAX_PILLAR);
        for (int x = Math.max(box.minX(), whole.minX()); x <= Math.min(box.maxX(), whole.maxX()); x++) {
            for (int z = Math.max(box.minZ(), whole.minZ()); z <= Math.min(box.maxZ(), whole.maxZ()); z++) {
                pos.set(x, whole.minY(), z);
                if (!level.getBlockState(pos).is(state.getBlock())) {
                    continue;
                }
                for (int y = whole.minY() - 1; y > floor; y--) {
                    pos.setY(y);
                    BlockState below = level.getBlockState(pos);
                    if (below.blocksMotion() && below.getFluidState().isEmpty()) {
                        break;
                    }
                    level.setBlock(pos, state, 2);
                }
            }
        }
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.AFLOAT.get();
    }
}
