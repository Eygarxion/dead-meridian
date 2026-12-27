package com.eygarxion.deadmeridian.world.city;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CaveVines;
import net.minecraft.world.level.block.GrowingPlantHeadBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.VineBlock;
import net.minecraft.world.level.block.state.BlockState;

final class CityGrowth {
    static final double TAKEN = 0.63;
    static final double FRINGE = 0.55;
    private static final BlockState GRASS = Blocks.GRASS_BLOCK.defaultBlockState();
    private static final BlockState MOSS = Blocks.MOSS_BLOCK.defaultBlockState();
    private static final BlockState ROOTED = Blocks.ROOTED_DIRT.defaultBlockState();
    private static final BlockState COARSE = Blocks.COARSE_DIRT.defaultBlockState();
    private static final BlockState CRACKED = Blocks.MOSSY_COBBLESTONE.defaultBlockState();
    private static final BlockState MOSSY = Blocks.MOSSY_STONE_BRICKS.defaultBlockState();
    private static final BlockState LOG = Blocks.OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.Y);
    private static final BlockState WOOD = Blocks.OAK_WOOD.defaultBlockState();
    private static final BlockState STRAND = Blocks.CAVE_VINES_PLANT.defaultBlockState().setValue(CaveVines.BERRIES, false);
    private static final BlockState TIP = Blocks.CAVE_VINES.defaultBlockState().setValue(CaveVines.BERRIES, false)
            .setValue(GrowingPlantHeadBlock.AGE, GrowingPlantHeadBlock.MAX_AGE);

    private CityGrowth() {
    }

    private static double lattice(CityPlan.Context plan, int i, int j, int salt) {
        return CityPlan.random(plan.seed() + salt * 0x2F0B4C47L, i, 71, j);
    }

    private static double smooth(CityPlan.Context plan, int x, int z, double cell, int salt) {
        double fx = x / cell;
        double fz = z / cell;
        int i = (int) Math.floor(fx);
        int j = (int) Math.floor(fz);
        double a = fx - i;
        double b = fz - j;
        a = a * a * (3 - 2 * a);
        b = b * b * (3 - 2 * b);
        double north = lattice(plan, i, j, salt) * (1 - a) + lattice(plan, i + 1, j, salt) * a;
        double south = lattice(plan, i, j + 1, salt) * (1 - a) + lattice(plan, i + 1, j + 1, salt) * a;
        return north * (1 - b) + south * b;
    }

    static double wild(CityPlan.Context plan, int x, int z) {
        return smooth(plan, x, z, 9.0, 1) * 0.62 + smooth(plan, x, z, 3.7, 2) * 0.38;
    }

    static BlockState soil(CityPlan.Context plan, int x, int z, BlockState paved) {
        double wild = wild(plan, x, z);
        double r = CityPlan.random(plan.seed(), x, 72, z);
        if (wild > TAKEN) {
            return r < 0.56 ? GRASS : r < 0.9 ? MOSS : ROOTED;
        }
        if (wild > FRINGE) {
            return r < 0.34 ? MOSS : r < 0.52 ? COARSE : r < 0.68 ? CRACKED : r < 0.76 ? GRASS : paved;
        }
        return r < 0.02 ? MOSS : paved;
    }

    static BlockState crust(CityPlan.Context plan, int x, int z, BlockState paved) {
        double wild = wild(plan, x, z);
        double r = CityPlan.random(plan.seed(), x, 72, z);
        return wild > FRINGE && r < 0.6 ? r < 0.35 ? CRACKED : MOSSY : paved;
    }

    private static BlockState leaf(double r) {
        Block block = r < 0.74 ? Blocks.OAK_LEAVES : r < 0.93 ? Blocks.AZALEA_LEAVES : Blocks.FLOWERING_AZALEA_LEAVES;
        return block.defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
    }

    static void film(CityCanvas c, CityPlan.Context plan, int x, int y, int z) {
        if (wild(plan, x, z) > FRINGE && CityPlan.random(plan.seed(), x, 79, z) < 0.45) {
            c.set(x, y, z, Blocks.MOSS_CARPET.defaultBlockState());
        }
    }

    static void sprout(CityCanvas c, CityPlan.Context plan, int x, int y, int z, BlockState soil, boolean bushes) {
        if (soil != GRASS && soil != MOSS && soil != ROOTED && soil != COARSE) {
            return;
        }
        double r = CityPlan.random(plan.seed(), x, 73, z);
        BlockState plant;
        if (r < 0.3) {
            plant = Blocks.SHORT_GRASS.defaultBlockState();
        } else if (r < 0.42) {
            plant = Blocks.FERN.defaultBlockState();
        } else if (r < 0.5) {
            plant = Blocks.MOSS_CARPET.defaultBlockState();
        } else if (r < 0.52) {
            plant = Blocks.DANDELION.defaultBlockState();
        } else if (r < 0.54) {
            plant = Blocks.OXEYE_DAISY.defaultBlockState();
        } else if (bushes && r < 0.575) {
            plant = Blocks.AZALEA.defaultBlockState();
        } else if (bushes && r < 0.585) {
            plant = Blocks.FLOWERING_AZALEA.defaultBlockState();
        } else if (bushes && r < 0.62) {
            plant = leaf((r - 0.585) / 0.035);
        } else {
            return;
        }
        c.set(x, y, z, plant);
    }

    static void tree(CityCanvas c, CityPlan.Context plan, int x, int z, int ground, int height, int spread) {
        long key = CityPlan.mix(plan.seed(), x, 74, z);
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                double r = CityPlan.random(key, dx, 1, dz);
                if (dx == 0 && dz == 0 || r < 0.62) {
                    c.set(x + dx, ground, z + dz, dx == 0 && dz == 0 || r < 0.3 ? ROOTED : MOSS);
                }
                if (Math.abs(dx) + Math.abs(dz) == 1 && r < 0.42 && c.writable(x + dx, z + dz) && c.get(x + dx, ground + 1, z + dz).canBeReplaced()) {
                    c.set(x + dx, ground + 1, z + dz, WOOD);
                }
            }
        }
        for (int y = 1; y <= height; y++) {
            c.set(x, ground + y, z, LOG);
        }
        for (int dy = -2; dy <= 2; dy++) {
            double reach = spread + 0.45 - Math.abs(dy + 0.3) * 0.62;
            for (int dx = -spread; dx <= spread; dx++) {
                for (int dz = -spread; dz <= spread; dz++) {
                    if (dx == 0 && dz == 0 && dy <= 0) {
                        continue;
                    }
                    double r = CityPlan.random(key, dx, 40 + dy, dz);
                    if (dx * dx + dz * dz <= (reach - r * 0.5) * (reach - r * 0.5)) {
                        c.set(x + dx, ground + height + dy, z + dz, leaf(CityPlan.random(key, dx, 60 + dy, dz)));
                    }
                }
            }
        }
    }

    static void cling(CityCanvas c, long key, int x, int z, int bottom, int top, Direction wall) {
        if (CityPlan.random(key, x, 77, z) > 0.7) {
            return;
        }
        int end = top - 2 - (int) (CityPlan.random(key, x, 78, z) * (top - bottom - 1));
        BlockState vine = Blocks.VINE.defaultBlockState().setValue(VineBlock.getPropertyForFace(wall), true);
        for (int y = top; y >= Math.max(bottom, end); y--) {
            c.set(x, y, z, vine);
        }
    }

    static void hang(CityCanvas c, long key, int x, int top, int z, int longest, int floor) {
        double r = CityPlan.random(key, x, 75, z);
        if (r > 0.34) {
            return;
        }
        int length = 1 + (int) (CityPlan.random(key, x, 76, z) * longest);
        for (int i = 0; i < length && top - i > floor; i++) {
            c.set(x, top - i, z, i == length - 1 || top - i - 1 <= floor ? TIP : STRAND);
        }
    }
}
