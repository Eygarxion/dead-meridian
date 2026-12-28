package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import com.eygarxion.deadmeridian.world.population.Populations;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnPlacements;

import java.util.List;
import java.util.function.Supplier;

public final class Hordes {
    private record Entry(int weight, Supplier<? extends EntityType<? extends Mob>> type) {
    }

    private static final List<Entry> POOL = List.of(
            new Entry(140, () -> EntityType.ZOMBIE),
            new Entry(14, ModEntities.RUNNER),
            new Entry(8, ModEntities.CRAWLER),
            new Entry(7, ModEntities.SWOLLEN),
            new Entry(6, ModEntities.BLIND));

    private static final int BODY = 2;
    private static final int TOTAL = POOL.stream().mapToInt(Entry::weight).sum();

    private Hordes() {
    }

    public static int summon(ServerLevel level, LivingEntity target, int count, int minDistance, int maxDistance) {
        int near = level.getEntitiesOfClass(Mob.class, target.getBoundingBox().inflate(48.0), m -> m.isAlive() && m.getType().is(ModTags.ZOMBIES))
                .size();
        if (Populations.zombiesLoaded() >= PopulationConfig.WORLD_CAP.get()) {
            return 0;
        }
        count = Math.min(Math.min(count, PopulationConfig.SUMMON_LIMIT.get() - near), RaidManager.room(target));
        int spawned = 0;
        RandomSource random = level.getRandom();
        for (int attempt = 0; attempt < count * 6 && spawned < count; attempt++) {
            EntityType<? extends Mob> type = pick(random);
            BlockPos pos = findSpot(level, type, target, random, minDistance, maxDistance);
            if (pos == null) {
                continue;
            }
            Mob mob = type.create(level);
            if (mob == null) {
                continue;
            }
            mob.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
            mob.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.REINFORCEMENT, null);
            mob.setTarget(target);
            level.addFreshEntityWithPassengers(mob);
            spawned++;
        }
        return spawned;
    }

    private static EntityType<? extends Mob> pick(RandomSource random) {
        int roll = random.nextInt(TOTAL);
        for (Entry entry : POOL) {
            roll -= entry.weight();
            if (roll < 0) {
                return entry.type().get();
            }
        }
        return EntityType.ZOMBIE;
    }

    static BlockPos findSpot(ServerLevel level, EntityType<? extends Mob> type, LivingEntity target, RandomSource random, int min, int max) {
        double angle = random.nextDouble() * Math.PI * 2.0;
        double distance = Mth.nextDouble(random, min, max);
        return findSpotNear(level, type,
                BlockPos.containing(target.getX() + Math.cos(angle) * distance, target.getY(), target.getZ() + Math.sin(angle) * distance));
    }

    static BlockPos findSpotNear(ServerLevel level, EntityType<? extends Mob> type, BlockPos around) {
        int x = around.getX();
        int z = around.getZ();
        int baseY = around.getY();
        for (int dy = 0; dy <= 10; dy++) {
            for (int sign : new int[]{1, -1}) {
                BlockPos pos = new BlockPos(x, baseY + dy * sign, z);
                if (Chunks.ready(level, pos, BODY) && SpawnPlacements.isSpawnPositionOk(type, level, pos)
                        && level.noCollision(type.getSpawnAABB(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5))) {
                    return pos;
                }
            }
        }
        return null;
    }
}
