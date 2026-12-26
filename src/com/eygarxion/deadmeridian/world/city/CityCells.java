package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.world.population.Cell;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureSet;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

public final class CityCells {
    private static final int HEIGHT = 64;
    private static final int HORDE_REACH = 5;
    private static final float CAMP_CLEARED = 0.3F;
    private static final Map<CityPlan, List<Cell>> CACHE = Collections.synchronizedMap(new WeakHashMap<>());

    private CityCells() {
    }

    public static List<Cell> near(ServerLevel level, BlockPos pos, int radius) {
        StructureSet set = level.registryAccess().registryOrThrow(Registries.STRUCTURE_SET).get(CityPlans.SET);
        Structure city = level.registryAccess().registryOrThrow(Registries.STRUCTURE).get(CityPlans.CITY);
        if (set == null || city == null || !(set.placement() instanceof CityPlacement placement)) {
            return List.of();
        }
        List<Cell> out = new ArrayList<>();
        int reach = CityPlan.DISTRICT * 16 * (CityPlan.DISTRICT_REACH + 1) + radius;
        for (ChunkPos center : placement.centersNear(level.getSeed(), pos.getX() >> 4, pos.getZ() >> 4)) {
            if (Math.abs(center.getMiddleBlockX() - pos.getX()) > reach || Math.abs(center.getMiddleBlockZ() - pos.getZ()) > reach) {
                continue;
            }
            CityPlan plan = CityPlans.ready(level.getSeed(), center, level.getChunkSource().getGenerator(), level.getChunkSource().randomState(),
                    level, city.biomes(), level.registryAccess());
            if (plan == null || !plan.valid) {
                continue;
            }
            for (Cell cell : CACHE.computeIfAbsent(plan, p -> cells(level, p))) {
                BoundingBox b = cell.box();
                int dx = Math.max(0, Math.max(b.minX() - pos.getX(), pos.getX() - b.maxX()));
                int dz = Math.max(0, Math.max(b.minZ() - pos.getZ(), pos.getZ() - b.maxZ()));
                if (dx * dx + dz * dz <= radius * radius) {
                    out.add(cell);
                }
            }
        }
        return out;
    }

    public static void invalidate() {
        CACHE.clear();
    }

    private static List<Cell> cells(ServerLevel level, CityPlan plan) {
        long seed = level.getSeed();
        List<int[]> camps = new ArrayList<>();
        for (CityPlan.Lot lot : plan.lots) {
            if (CityPopulation.camp(seed, lot.area(), lot.zone())) {
                CityPlan.Rect a = lot.area();
                camps.add(new int[]{(a.x0() + a.x1()) >> 1, (a.z0() + a.z1()) >> 1});
            }
        }
        double bias = PopulationConfig.CITY_BIAS.get();
        double respawn = PopulationConfig.CITY_RESPAWN_DAYS.get();
        double share = PopulationConfig.RESPAWN_SHARE.get();
        int buffer = PopulationConfig.CAMP_BUFFER.get();
        List<Cell> cells = new ArrayList<>();
        for (CityPlan.Lot lot : plan.lots) {
            CityPlan.Rect a = lot.area();
            long hash = CityPopulation.hash(seed, a);
            boolean camp = CityPopulation.camp(seed, a, lot.zone());
            int cx = (a.x0() + a.x1()) >> 1;
            int cz = (a.z0() + a.z1()) >> 1;
            double factor = tier(hash) * (camp ? CAMP_CLEARED : 1.0);
            if (!camp) {
                for (int[] c : camps) {
                    if ((long) (c[0] - cx) * (c[0] - cx) + (long) (c[1] - cz) * (c[1] - cz) <= (long) buffer * buffer) {
                        factor *= PopulationConfig.CAMP_BUFFER_FACTOR.get();
                        break;
                    }
                }
            }
            double expected = PopulationConfig.RESIDENTS[lot.zone().ordinal()].get() * (a.x1() - a.x0() + 1) * (a.z1() - a.z0() + 1) / 256.0 * factor;
            int zombies = (int) Math.round(expected);
            int bandits = camp ? 2 + (int) Math.floorMod(hash >>> 24, 5L) : 0;
            if (zombies + bandits == 0) {
                continue;
            }
            BoundingBox box = new BoundingBox(a.x0(), plan.ground - 4, a.z0(), a.x1(), plan.ground + HEIGHT, a.z1());
            BlockPos campfire = camp ? new BlockPos(cx, plan.ground + 1, cz) : null;
            cells.add(new Cell(hash ^ 0x4C4F54L, box, List.of(box), zombies, bandits, 1.0F, zombies + bandits, respawn, share, bias, campfire,
                    false));
        }
        for (CityPlan.Street street : plan.streets) {
            if (!street.node() || street.style() == CityPlan.Style.TRAIL || street.style() == CityPlan.Style.TRACK) {
                continue;
            }
            CityPlan.Rect a = street.area();
            long hash = CityPopulation.hash(seed ^ 0x5DEECE66DL, a);
            if ((hash >>> 20 & 1023) >= PopulationConfig.HORDE_CHANCE.get() * 1024.0) {
                continue;
            }
            int cx = (a.x0() + a.x1()) >> 1;
            int cz = (a.z0() + a.z1()) >> 1;
            int size = 3 + (int) Math.floorMod(hash >>> 32, 5L);
            BoundingBox box = new BoundingBox(cx - HORDE_REACH, plan.ground - 2, cz - HORDE_REACH, cx + HORDE_REACH, plan.ground + 8,
                    cz + HORDE_REACH);
            cells.add(new Cell(hash ^ 0x484F5244L, box, List.of(box), size, 0, 1.0F, size, respawn, share, 8.0, null, false));
        }
        return cells;
    }

    private static double tier(long hash) {
        double r = (hash >>> 40 & 1023) / 1024.0;
        double quiet = PopulationConfig.QUIET_LOTS.get();
        double light = PopulationConfig.LIGHT_LOTS.get();
        if (r < quiet) {
            return 0.0;
        }
        if (r < quiet + light) {
            return 0.5;
        }
        return r >= 1.0 - PopulationConfig.DENSE_LOTS.get() ? 1.8 : 1.0;
    }
}
