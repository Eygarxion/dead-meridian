package com.eygarxion.deadmeridian.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.WeightedRandomList;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

public final class AnimalPopulation {
    private static final int INTERVAL = 400;
    private static final int TARGET = 18;
    private static final double COUNT_RANGE = 72.0;
    private static final int SPREAD = 3;
    private static final int BODY = 2;

    private AnimalPopulation() {
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD || level.getGameTime() % INTERVAL != 0) {
            return;
        }
        if (!level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) {
            return;
        }
        for (ServerPlayer player : level.players()) {
            if (player.isSpectator()) {
                continue;
            }
            int animals = level.getEntitiesOfClass(Animal.class, new AABB(player.blockPosition()).inflate(COUNT_RANGE), Entity::isAlive).size();
            if (animals < TARGET) {
                herd(level, player, level.getRandom());
            }
        }
    }

    private static void herd(ServerLevel level, ServerPlayer player, RandomSource random) {
        double angle = random.nextDouble() * Math.PI * 2.0;
        double distance = 40.0 + random.nextDouble() * 24.0;
        int x = (int) (player.getX() + Math.cos(angle) * distance);
        int z = (int) (player.getZ() + Math.sin(angle) * distance);
        if (!Chunks.ready(level, new BlockPos(x, 0, z), SPREAD + BODY)) {
            return;
        }
        BlockPos ground = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, new BlockPos(x, 0, z));
        if (SafeZones.get(level).near(ground, 16) != null) {
            return;
        }
        WeightedRandomList<MobSpawnSettings.SpawnerData> pool = level.getBiome(ground).value().getMobSettings().getMobs(MobCategory.CREATURE);
        MobSpawnSettings.SpawnerData data = pool.getRandom(random).orElse(null);
        if (data == null) {
            return;
        }
        int size = data.minCount + random.nextInt(Math.max(1, data.maxCount - data.minCount + 1));
        for (int i = 0; i < Math.max(1, size); i++) {
            BlockPos at = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                    ground.offset(random.nextInt(2 * SPREAD + 1) - SPREAD, 0, random.nextInt(2 * SPREAD + 1) - SPREAD));
            EntityType<?> type = data.type;
            if (!SpawnPlacements.isSpawnPositionOk(type, level, at)
                    || !SpawnPlacements.checkSpawnRules(type, level, MobSpawnType.NATURAL, at, random)) {
                continue;
            }
            Entity entity = type.create(level);
            if (!(entity instanceof Mob mob)) {
                continue;
            }
            mob.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
            if (!level.noCollision(mob)) {
                continue;
            }
            EventHooks.finalizeMobSpawn(mob, level, level.getCurrentDifficultyAt(at), MobSpawnType.NATURAL, null);
            level.addFreshEntityWithPassengers(mob);
        }
    }
}
