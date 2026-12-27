package com.eygarxion.deadmeridian.world.town;

import com.eygarxion.deadmeridian.world.city.CityPlan;
import com.eygarxion.deadmeridian.world.population.Cell;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;

import java.util.ArrayList;
import java.util.List;

public final class TownCells {
    private static final double RESIDENTS = 0.85;
    private static final double CAMP_CLEARED = 0.3;
    private static final int HORDE_REACH = 5;
    private static final int HORDE_LEAST = 3;
    private static final int HORDE_SPREAD = 4;

    private TownCells() {
    }

    public static List<Cell> of(StructureStart start) {
        double respawn = PopulationConfig.CITY_RESPAWN_DAYS.get();
        double share = PopulationConfig.RESPAWN_SHARE.get();
        List<Cell> cells = new ArrayList<>();
        for (StructurePiece piece : start.getPieces()) {
            if (piece instanceof TownPieces.Lot lot) {
                resident(cells, lot, respawn, share);
            } else if (piece instanceof TownPieces.Street street && street.street().kind() == TownPlan.Kind.NODE) {
                horde(cells, street, respawn, share);
            }
        }
        return cells;
    }

    private static void resident(List<Cell> cells, TownPieces.Lot lot, double respawn, double share) {
        long key = lot.key();
        CityPlan.Rect a = lot.area();
        BoundingBox box = lot.getBoundingBox();
        double chunks = box.getXSpan() * box.getZSpan() / 256.0;
        boolean camp = CityPlan.random(key, 1, 0, 0) < PopulationConfig.CAMPS[2].get();
        double tier = CityPlan.random(key, 2, 0, 0);
        double factor = tier < PopulationConfig.QUIET_LOTS.get() ? 0.0 : tier < PopulationConfig.QUIET_LOTS.get() + PopulationConfig.LIGHT_LOTS.get() ? 0.5
                : tier >= 1.0 - PopulationConfig.DENSE_LOTS.get() ? 1.6 : 1.0;
        int zombies = (int) Math.round(PopulationConfig.RESIDENTS[1].get() * RESIDENTS * chunks * factor * (camp ? CAMP_CLEARED : 1.0));
        int bandits = camp ? 2 + (int) (CityPlan.random(key, 3, 0, 0) * 3) : 0;
        if (zombies + bandits > 0) {
            BlockPos fire = camp ? new BlockPos((a.x0() + a.x1()) >> 1, lot.ground() + 1, (a.z0() + a.z1()) >> 1) : null;
            cells.add(new Cell(key, box, List.of(box), zombies, bandits, 1.0F, zombies + bandits, respawn, share, PopulationConfig.CITY_BIAS.get(),
                    fire, false));
        }
    }

    private static void horde(List<Cell> cells, TownPieces.Street street, double respawn, double share) {
        long key = CityPlan.mix(street.street().key(), 61, 0, 0);
        if (CityPlan.random(key, 1, 0, 0) >= PopulationConfig.HORDE_CHANCE.get()) {
            return;
        }
        CityPlan.Rect a = street.street().area();
        int x = (a.x0() + a.x1()) >> 1;
        int z = (a.z0() + a.z1()) >> 1;
        int size = HORDE_LEAST + (int) (CityPlan.random(key, 2, 0, 0) * HORDE_SPREAD);
        BoundingBox box = new BoundingBox(x - HORDE_REACH, street.ground() - 2, z - HORDE_REACH, x + HORDE_REACH, street.ground() + 8, z + HORDE_REACH);
        cells.add(new Cell(key, box, List.of(box), size, 0, 1.0F, size, respawn, share, 8.0, null, false));
    }
}
