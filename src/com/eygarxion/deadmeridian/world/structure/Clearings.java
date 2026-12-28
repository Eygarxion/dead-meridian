package com.eygarxion.deadmeridian.world.structure;

import com.eygarxion.deadmeridian.DeadMeridian;
import it.unimi.dsi.fastutil.longs.LongSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Predicate;

public final class Clearings {
    private static final List<BoundingBox> BOXES = new CopyOnWriteArrayList<>();

    private static final Set<String> SITES = Set.of("aid_point", "car_crash", "cargo_spot", "evac_point", "gas_station", "heli_crash", "hospital",
            "house", "military_base", "plane_crash", "prison", "radio_tower", "research_facility", "road_works", "safe_zone_desert",
            "safe_zone_plains", "school", "scrapyard", "small_camp", "small_shelter", "town", "truck_crash", "waste_depot");
    private static final int EDGE = 2;
    public static final int CROWN = 8;
    private static final int BURIED_EDGE = 6;
    private static final int CRUST = 4;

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
        return any(level, pos, deep ? BURIED_EDGE : EDGE, SITES::contains, start -> touches(start, pos, deep));
    }

    public static boolean occupied(WorldGenLevel level, BlockPos pos) {
        return any(level, pos, EDGE, path -> true, start -> touches(start, pos, false));
    }

    public static boolean surface(WorldGenLevel level, BlockPos pos) {
        return level.hasChunk(pos.getX() >> 4, pos.getZ() >> 4)
                && pos.getY() >= level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG, pos.getX(), pos.getZ()) - CRUST;
    }

    public static boolean doomed(WorldGenLevel level, BlockPos pos) {
        return any(level, pos, CROWN, path -> true, start -> levels(start, pos));
    }

    public static boolean cut(WorldGenLevel level, BlockPos pos) {
        return any(level, pos, CROWN, path -> true, start -> cuts((WorldGenRegion) level, start, pos));
    }

    private static boolean any(WorldGenLevel level, BlockPos pos, int reach, Predicate<String> names, Predicate<StructureStart> test) {
        if (!(level instanceof WorldGenRegion region)) {
            return false;
        }
        Registry<Structure> registry = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (int x = pos.getX() - reach >> 4; x <= pos.getX() + reach >> 4; x++) {
            for (int z = pos.getZ() - reach >> 4; z <= pos.getZ() + reach >> 4; z++) {
                if (region.getCenter().getChessboardDistance(x, z) > 1) {
                    continue;
                }
                for (Map.Entry<Structure, LongSet> entry : region.getChunk(x, z).getAllReferences().entrySet()) {
                    if (!ours(registry, entry.getKey(), names)) {
                        continue;
                    }
                    for (long key : entry.getValue()) {
                        StructureStart start = start(region, entry.getKey(), ChunkPos.getX(key), ChunkPos.getZ(key));
                        if (start != null && start.isValid() && test.test(start)) {
                            return true;
                        }
                    }
                }
            }
        }
        return false;
    }

    private static boolean levels(StructureStart start, BlockPos pos) {
        if (start.getStructure() instanceof FlatJigsawStructure flat) {
            return flat.levels(start.getPieces(), pos);
        }
        for (StructurePiece piece : start.getPieces()) {
            if (piece instanceof Slope slope) {
                if (slope.levels(pos)) {
                    return true;
                }
                continue;
            }
            BoundingBox box = piece.getBoundingBox();
            if (pos.getX() >= box.minX() - CROWN && pos.getX() <= box.maxX() + CROWN && pos.getZ() >= box.minZ() - CROWN
                    && pos.getZ() <= box.maxZ() + CROWN && pos.getY() >= box.minY() - CROWN) {
                return true;
            }
        }
        return false;
    }

    private static boolean cuts(WorldGenRegion region, StructureStart start, BlockPos pos) {
        for (StructurePiece piece : start.getPieces()) {
            BoundingBox box = piece.getBoundingBox();
            int minX = Math.max(box.minX(), pos.getX() - CROWN);
            int maxX = Math.min(box.maxX(), pos.getX() + CROWN);
            int minZ = Math.max(box.minZ(), pos.getZ() - CROWN);
            int maxZ = Math.min(box.maxZ(), pos.getZ() + CROWN);
            if (piece instanceof Slope || minX > maxX || minZ > maxZ || pos.getY() < box.minY() - CROWN) {
                continue;
            }
            for (int x = minX >> 4; x <= maxX >> 4; x++) {
                for (int z = minZ >> 4; z <= maxZ >> 4; z++) {
                    if (region.getCenter().getChessboardDistance(x, z) == 1
                            && !region.getChunk(x, z).getPersistedStatus().isOrAfter(ChunkStatus.FEATURES)) {
                        return true;
                    }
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
            if (piece instanceof Slope) {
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

    private static boolean ours(Registry<Structure> registry, Structure structure, Predicate<String> names) {
        ResourceLocation key = registry.getKey(structure);
        return key != null && key.getNamespace().equals(DeadMeridian.MOD_ID) && names.test(key.getPath());
    }
}
