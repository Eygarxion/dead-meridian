package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.eygarxion.deadmeridian.world.structure.layout.Layer;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.Vec3i;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadType;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;
import java.util.Optional;


public class DistributedPlacement extends RandomSpreadStructurePlacement {
    public static final MapCodec<DistributedPlacement> CODEC = RecordCodecBuilder.<DistributedPlacement>mapCodec(instance -> instance.group(
            Codec.intRange(2, 4096).fieldOf("spacing").forGetter(DistributedPlacement::spacing),
            Codec.intRange(0, 4096).fieldOf("separation").forGetter(DistributedPlacement::separation),
            Codec.INT.fieldOf("salt").forGetter(DistributedPlacement::salt)
    ).apply(instance, DistributedPlacement::new)).validate(p -> p.spacing() <= p.separation()
            ? DataResult.error(() -> "Spacing has to be larger than separation") : DataResult.success(p));

    public DistributedPlacement(int spacing, int separation, int salt) {
        super(Vec3i.ZERO, FrequencyReductionMethod.DEFAULT, 1.0F, salt, Optional.empty(), spacing, separation, RandomSpreadType.LINEAR);
    }

    @Override
    public int salt() {
        return super.salt();
    }

    @Override
    public ChunkPos getPotentialStructureChunk(long seed, int x, int z) {
        int[] chunk = Layer.candidateChunk(seed, spacing(), separation(), salt(), Math.floorDiv(x, spacing()), Math.floorDiv(z, spacing()));
        return new ChunkPos(chunk[0], chunk[1]);
    }

    @Override
    public StructurePlacementType<?> type() {
        return ModStructures.DISTRIBUTED_PLACEMENT.get();
    }
}
