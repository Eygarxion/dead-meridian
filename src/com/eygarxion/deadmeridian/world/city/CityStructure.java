package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureSet;
import net.minecraft.world.level.levelgen.structure.StructureType;

import java.util.List;
import java.util.Optional;

public class CityStructure extends Structure {
    public static final MapCodec<CityStructure> CODEC = simpleCodec(CityStructure::new);

    public CityStructure(StructureSettings settings) {
        super(settings);
    }

    @Override
    public Optional<GenerationStub> findValidGenerationPoint(GenerationContext context) {
        StructureSet set = context.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(CityPlans.SET);
        if (set != null && set.placement() instanceof CityPlacement placement) {
            ChunkPos center = placement.centerFor(context.seed(), context.chunkPos().x, context.chunkPos().z);
            if (center != null && CityPlans.forced(context.seed(), center)) {
                return findGenerationPoint(context);
            }
        }
        return super.findValidGenerationPoint(context);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        StructureSet set = context.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(CityPlans.SET);
        if (set == null || !(set.placement() instanceof CityPlacement placement)) {
            return Optional.empty();
        }
        ChunkPos chunk = context.chunkPos();
        ChunkPos center = placement.centerFor(context.seed(), chunk.x, chunk.z);
        if (center == null) {
            return Optional.empty();
        }
        CityPlan plan = CityPlans.get(context.seed(), center, context.chunkGenerator(), context.randomState(), context.heightAccessor(), biomes(),
                context.registryAccess());
        if (!plan.valid) {
            return Optional.empty();
        }
        int di = (chunk.x - center.x) / CityPlan.DISTRICT;
        int dj = (chunk.z - center.z) / CityPlan.DISTRICT;
        List<StructurePiece> pieces = CityPieces.district(plan, di, dj, context.structureTemplateManager());
        if (pieces.isEmpty()) {
            return Optional.empty();
        }
        return Optional.of(new GenerationStub(new BlockPos(plan.centerX, plan.ground, plan.centerZ), builder -> pieces.forEach(builder::addPiece)));
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.CITY.get();
    }
}
