package com.eygarxion.deadmeridian.world.population;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import java.util.List;


public record Cell(long key, BoundingBox box, List<BoundingBox> parts, int zombies, int bandits, float specials, int cap, double respawnDays,
                   double respawnShare, double bias, BlockPos camp, boolean fixed) {
}
