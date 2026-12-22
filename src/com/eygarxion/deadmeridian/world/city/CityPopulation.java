package com.eygarxion.deadmeridian.world.city;

import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.neoforged.neoforge.event.EventHooks;
import java.util.List;
import java.util.function.Supplier;


final class CityPopulation {

    private record Entry(int weight, Supplier<? extends EntityType<? extends Mob>> type) {
    }

    private static final List<Entry> POOL = List.of(
            new Entry(140, () -> EntityType.ZOMBIE),
            new Entry(10, ModEntities.RUNNER),
            new Entry(7, ModEntities.CRAWLER),
            new Entry(6, ModEntities.SWOLLEN),
            new Entry(4, ModEntities.BLIND),
            new Entry(2, ModEntities.PROWLER),
            new Entry(2, ModEntities.SCREAMER),
            new Entry(2, ModEntities.SPITTER),
            new Entry(2, ModEntities.SNARE));
    private static final int TOTAL = POOL.stream().mapToInt(Entry::weight).sum();

    private CityPopulation() {
    }

    static void populate(WorldGenLevel level, CityPlan.Rect area, CityPlan.Zone zone, int ground, BoundingBox box) {
        if (!camp(level.getSeed(), area, zone)) {
            return;
        }
        BlockPos fire = new BlockPos((area.x0() + area.x1()) >> 1, ground + 1, (area.z0() + area.z1()) >> 1);
        if (box.isInside(fire) && standable(level, fire)) {
            level.setBlock(fire, Blocks.CAMPFIRE.defaultBlockState(), Block.UPDATE_CLIENTS);
        }
    }

    static boolean camp(long seed, CityPlan.Rect area, CityPlan.Zone zone) {
        return (hash(seed, area) >>> 12 & 1023) < PopulationConfig.CAMPS[zone.ordinal()].get() * 1024.0;
    }

    static void boss(WorldGenLevel level, CityPlan.Rect area, int ground, BoundingBox box, RandomSource random) {
        int cx = (area.x0() + area.x1()) >> 1;
        int cz = (area.z0() + area.z1()) >> 1;
        if (cx < box.minX() || cx > box.maxX() || cz < box.minZ() || cz > box.maxZ()) {
            return;
        }
        Mob boss = null;
        for (int attempt = 0; attempt < 8 && boss == null; attempt++) {
            BlockPos spot = spot(level, Math.max(box.minX(), cx - 4), Math.min(box.maxX(), cx + 4), Math.max(box.minZ(), cz - 4), Math.min(box.maxZ(), cz + 4),
                    ground, ground + 6, random, true);
            if (spot != null) {
                boss = spawn(level, ModEntities.BULWARK.get(), spot, random);
            }
        }
        gather(level, cx, cz, box, ground, 14 + random.nextInt(8), 7, random);
    }

    static void overpass(WorldGenLevel level, CityPlan.Rect area, int deck, BoundingBox box, RandomSource random) {
        int cx = (area.x0() + area.x1()) >> 1;
        int cz = (area.z0() + area.z1()) >> 1;
        if (cx < box.minX() || cx > box.maxX() || cz < box.minZ() || cz > box.maxZ()) {
            return;
        }
        BlockPos spot = new BlockPos(cx, deck + 1, cz);
        Mob boss = spawn(level, ModEntities.BULWARK.get(), spot, random);
        if (boss == null) {
            for (int dx = -3; dx <= 3 && boss == null; dx++) {
                boss = spawn(level, ModEntities.BULWARK.get(), spot.offset(dx, 0, 0), random);
            }
        }
        int ax = Math.max(box.minX(), area.x0() + 1);
        int bx = Math.min(box.maxX(), area.x1() - 1);
        int az = Math.max(box.minZ(), area.z0() + 1);
        int bz = Math.min(box.maxZ(), area.z1() - 1);
        int size = 14 + random.nextInt(8);
        for (int i = 0; i < size; i++) {
            BlockPos at = spot(level, ax, bx, az, bz, deck, deck + 2, random, true);
            if (at != null) {
                spawn(level, pick(random).get(), at, random);
            }
        }
    }

    private static void gather(WorldGenLevel level, int cx, int cz, BoundingBox box, int ground, int size, int reach, RandomSource random) {
        int ax = Math.max(box.minX(), cx - reach);
        int bx = Math.min(box.maxX(), cx + reach);
        int az = Math.max(box.minZ(), cz - reach);
        int bz = Math.min(box.maxZ(), cz + reach);
        for (int i = 0; i < size; i++) {
            BlockPos spot = spot(level, ax, bx, az, bz, ground, ground + 6, random, true);
            if (spot != null) {
                spawn(level, pick(random).get(), spot, random);
            }
        }
    }

    private static Mob spawn(WorldGenLevel level, EntityType<? extends Mob> type, BlockPos spot, RandomSource random) {
        Mob mob = type.create(level.getLevel());
        if (mob == null) {
            return null;
        }
        mob.moveTo(spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
        if (!level.noCollision(mob)) {
            return null;
        }
        EventHooks.finalizeMobSpawn(mob, level, level.getCurrentDifficultyAt(spot), MobSpawnType.STRUCTURE, null);
        mob.setPersistenceRequired();
        level.addFreshEntityWithPassengers(mob);
        return mob;
    }

    private static BlockPos spot(WorldGenLevel level, int x0, int x1, int z0, int z1, int ground, int top, RandomSource random, boolean lowest) {
        int span = Math.max(1, top - ground);
        for (int attempt = 0; attempt < 12; attempt++) {
            int x = x0 + random.nextInt(x1 - x0 + 1);
            int z = z0 + random.nextInt(z1 - z0 + 1);
            int start = lowest ? 0 : random.nextInt(span);
            for (int i = 0; i < span; i++) {
                BlockPos pos = new BlockPos(x, ground + 1 + (start + i) % span, z);
                if (standable(level, pos)) {
                    return pos;
                }
            }
        }
        return null;
    }

    private static boolean standable(WorldGenLevel level, BlockPos pos) {
        BlockState feet = level.getBlockState(pos);
        BlockState head = level.getBlockState(pos.above());
        return feet.getCollisionShape(level, pos).isEmpty() && head.getCollisionShape(level, pos.above()).isEmpty()
                && feet.getFluidState().isEmpty() && level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP);
    }

    private static Supplier<? extends EntityType<? extends Mob>> pick(RandomSource random) {
        int roll = random.nextInt(TOTAL);
        for (Entry entry : POOL) {
            roll -= entry.weight();
            if (roll < 0) {
                return entry.type();
            }
        }
        return POOL.get(0).type();
    }

    static long hash(long seed, CityPlan.Rect area) {
        long h = seed ^ (long) area.x0() * 0x9E3779B97F4A7C15L ^ (long) area.z0() * 0xC2B2AE3D27D4EB4FL;
        h ^= h >>> 33;
        h *= 0xFF51AFD7ED558CCDL;
        h ^= h >>> 33;
        return h;
    }
}
