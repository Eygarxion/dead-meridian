package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.town.TownPieces;
import it.unimi.dsi.fastutil.longs.LongSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CopyOnWriteArrayList;

public final class Clearings {
    private static final List<BoundingBox> BOXES = new CopyOnWriteArrayList<>();

    private static final Set<String> SITES = Set.of("aid_point", "car_crash", "cargo_spot", "evac_point", "gas_station", "heli_crash", "hospital",
            "house", "military_base", "plane_crash", "prison", "radio_tower", "research_facility", "road_works", "safe_zone_desert",
            "safe_zone_plains", "school", "scrapyard", "small_camp", "small_shelter", "town", "truck_crash", "waste_depot");
    private static final int EDGE = 2;
    private static final int BURIED_EDGE = 6;

    private Clearings() {
    }

    public static void reset() {
        BOXES.clear();
    }

    public static void add(int x, int z, int reach) {
        BOXES.add(new BoundingBox(x - reach, Integer.MIN_VALUE / 2, z - reach, x + reach, Integer.MAX_VALUE / 2, z + reach));
    }

    public static boolean covers(BlockPos pos) {
        for (BoundingBox box : BOXES) {
            if (pos.getX() >= box.minX() && pos.getX() <= box.maxX() && pos.getZ() >= box.minZ() && pos.getZ() <= box.maxZ()) {
                return true;
            }
        }
        return false;
    }

    public static boolean built(WorldGenLevel level, BlockPos pos, boolean deep) {
        if (!(level instanceof WorldGenRegion region)) {
            return false;
        }
        ChunkPos chunk = new ChunkPos(pos);
        if (!region.hasChunk(chunk.x, chunk.z)) {
            return false;
        }
        Map<Structure, LongSet> references = region.getChunk(chunk.x, chunk.z).getAllReferences();
        if (references.isEmpty()) {
            return false;
        }
        Registry<Structure> registry = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (Map.Entry<Structure, LongSet> entry : references.entrySet()) {
            if (!ours(registry, entry.getKey())) {
                continue;
            }
            for (long key : entry.getValue()) {
                StructureStart start = start(region, entry.getKey(), ChunkPos.getX(key), ChunkPos.getZ(key));
                if (start != null && start.isValid() && touches(start, pos, deep)) {
                    return true;
                }
            }
        }
        return false;
    }

    private static StructureStart start(WorldGenRegion region, Structure structure, int x, int z) {
        return region.hasChunk(x, z) ? region.getChunk(x, z, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(structure) : null;
    }

    private static boolean touches(StructureStart start, BlockPos pos, boolean deep) {
        int edge = deep ? BURIED_EDGE : EDGE;
        for (StructurePiece piece : start.getPieces()) {
            if (piece instanceof TownPieces.Edge) {
                continue;
            }
            BoundingBox box = piece.getBoundingBox();
            if (pos.getX() >= box.minX() - edge && pos.getX() <= box.maxX() + edge && pos.getZ() >= box.minZ() - edge
                    && pos.getZ() <= box.maxZ() + edge && (deep
                            ? pos.getY() >= box.minY() - BURIED_EDGE && pos.getY() <= box.maxY() + BURIED_EDGE : pos.getY() >= box.minY() - 8)) {
                return true;
            }
        }
        return false;
    }

    private static boolean ours(Registry<Structure> registry, Structure structure) {
        ResourceLocation key = registry.getKey(structure);
        return key != null && key.getNamespace().equals(DeadMeridian.MOD_ID) && SITES.contains(key.getPath());
    }
}
