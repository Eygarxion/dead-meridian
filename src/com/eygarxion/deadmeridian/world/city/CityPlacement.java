package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.registry.ModStructures;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.Vec3i;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadStructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.RandomSpreadType;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;


public class CityPlacement extends RandomSpreadStructurePlacement {
    public static final MapCodec<CityPlacement> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Codec.intRange(2, 4096).fieldOf("spacing").forGetter(CityPlacement::spacing),
            Codec.intRange(0, 4096).fieldOf("separation").forGetter(CityPlacement::separation),
            Codec.INT.fieldOf("salt").forGetter(CityPlacement::salt)
    ).apply(instance, CityPlacement::new));

    private static final Map<Long, ChunkPos> MOVED = new ConcurrentHashMap<>();

    public CityPlacement(int spacing, int separation, int salt) {
        super(Vec3i.ZERO, FrequencyReductionMethod.DEFAULT, 1.0F, salt, Optional.empty(), spacing, separation, RandomSpreadType.LINEAR);
    }

    @Override
    public int salt() {
        return super.salt();
    }

    @Override
    public ChunkPos getPotentialStructureChunk(long seed, int x, int z) {
        ChunkPos moved = MOVED.get(region(seed, Math.floorDiv(x, spacing()), Math.floorDiv(z, spacing())));
        return moved != null ? moved : super.getPotentialStructureChunk(seed, x, z);
    }

    public void move(long seed, ChunkPos center) {
        MOVED.put(region(seed, Math.floorDiv(center.x, spacing()), Math.floorDiv(center.z, spacing())), center);
    }

    public void unmove(long seed, ChunkPos center) {
        MOVED.remove(region(seed, Math.floorDiv(center.x, spacing()), Math.floorDiv(center.z, spacing())));
    }

    private static long region(long seed, int rx, int rz) {
        return CityPlan.mix(seed, rx, 1, rz);
    }

    @Override
    protected boolean isPlacementChunk(ChunkGeneratorStructureState state, int x, int z) {
        return centerFor(state.getLevelSeed(), x, z) != null;
    }

    public ChunkPos centerFor(long seed, int x, int z) {
        int step = CityPlan.DISTRICT;
        int reach = step * CityPlan.DISTRICT_REACH;
        for (ChunkPos center : centersNear(seed, x, z)) {
            int dx = x - center.x;
            int dz = z - center.z;
            if (Math.abs(dx) <= reach && Math.abs(dz) <= reach && dx % step == 0 && dz % step == 0) {
                return center;
            }
        }
        return null;
    }

    public List<ChunkPos> centersNear(long seed, int x, int z) {
        List<ChunkPos> out = new ArrayList<>(9);
        int rx = Math.floorDiv(x, spacing());
        int rz = Math.floorDiv(z, spacing());
        for (int a = -1; a <= 1; a++) {
            for (int b = -1; b <= 1; b++) {
                out.add(getPotentialStructureChunk(seed, (rx + a) * spacing(), (rz + b) * spacing()));
            }
        }
        return out;
    }

    @Override
    public StructurePlacementType<?> type() {
        return ModStructures.CITY_PLACEMENT.get();
    }
}
