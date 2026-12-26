package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;

public final class ZombieSpawner {
    private static final int FULL_SHARE_PLAYERS = 4;
    private static final int INTERVAL = 40;
    private static final float CITY_CROWD = 2.1F;
    private static final float CITY_CROWD_DAY = 1.5F;
    private static final int JOIN_QUIET = 600;
    private static final int JOIN_RAMP = 2400;
    private static final Map<UUID, Long> JOINED = new HashMap<>();
    private static final ResourceKey<Structure> CITY = ResourceKey.create(Registries.STRUCTURE, DeadMeridian.id("city"));
    private static final TagKey<Structure> INFESTED = TagKey.create(Registries.STRUCTURE, DeadMeridian.id("infested"));

    private record Entry(int day, int night, Supplier<? extends EntityType<? extends Mob>> type) {
    }

    private static final List<Entry> POOL = List.of(
            new Entry(160, 140, () -> EntityType.ZOMBIE),
            new Entry(8, 10, ModEntities.RUNNER),
            new Entry(8, 7, ModEntities.CRAWLER),
            new Entry(5, 6, ModEntities.SWOLLEN),
            new Entry(3, 4, ModEntities.BLIND),
            new Entry(1, 2, ModEntities.PROWLER),
            new Entry(2, 2, ModEntities.SCREAMER),
            new Entry(2, 2, ModEntities.SPITTER),
            new Entry(1, 2, ModEntities.SNARE));

    private ZombieSpawner() {
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        JOINED.put(event.getEntity().getUUID(), event.getEntity().level().getGameTime());
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        JOINED.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD || level.getGameTime() % INTERVAL != 0) {
            return;
        }
        if (level.getDifficulty() == Difficulty.PEACEFUL || !level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) {
            return;
        }
        List<ServerPlayer> players = level.players().stream().filter(p -> p.isAlive() && !p.isSpectator() && !p.isCreative()).toList();
        if (players.isEmpty()) {
            return;
        }
        boolean night = !level.isDay();
        double share = players.size() <= FULL_SHARE_PLAYERS ? 1.0 : Math.sqrt((double) FULL_SHARE_PLAYERS / players.size());
        int base = night ? PopulationConfig.NIGHT_PER_PLAYER.get() : PopulationConfig.DAY_PER_PLAYER.get();
        int localCap = Math.max(1, (int) Math.round(base * DayEscalation.density(level) * share));
        Structure city = level.registryAccess().registryOrThrow(Registries.STRUCTURE).get(CITY);
        for (ServerPlayer player : players) {
            if (RaidManager.active(player)) {
                continue;
            }
            long sinceJoin = level.getGameTime() - JOINED.getOrDefault(player.getUUID(), Long.MIN_VALUE / 2);
            if (sinceJoin >= 0 && sinceJoin < JOIN_QUIET) {
                continue;
            }
            boolean warming = sinceJoin >= 0 && sinceJoin < JOIN_RAMP;
            boolean crowded = city != null && level.structureManager().getStructureAt(player.blockPosition(), city).isValid();
            int nearby = level.getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(56.0, 32.0, 56.0),
                    m -> m.isAlive() && m.getType().is(ModTags.ZOMBIES)).size();
            int missing = (crowded ? Math.round(localCap * (night ? CITY_CROWD : CITY_CROWD_DAY)) : localCap) - nearby;
            if (missing > 0 && (night || level.getRandom().nextFloat() < PopulationConfig.DAY_CHANCE.get())
                    && (!warming || level.getRandom().nextBoolean())) {
                spawnAround(level, player, !warming && night && missing > 4 ? (crowded ? 3 : 2) : 1, night);
            }
        }
    }

    private static void spawnAround(ServerLevel level, ServerPlayer player, int count, boolean night) {
        RandomSource random = level.getRandom();
        for (int attempt = 0; attempt < count * 4 && count > 0; attempt++) {
            EntityType<? extends Mob> type = pick(random, night, DayEscalation.specialChance(level));
            BlockPos pos = Hordes.findSpot(level, type, player, random, 24, 48);
            if (pos == null || !level.canSeeSky(pos) && level.getMaxLocalRawBrightness(pos) >= 8) {
                continue;
            }
            if (level.structureManager().getStructureWithPieceAt(pos, INFESTED).isValid()) {
                continue;
            }
            if (type == EntityType.ZOMBIE && level.getBiome(pos).is(BiomeTags.HAS_DESERT_PYRAMID)) {
                type = EntityType.HUSK;
            }
            Mob mob = type.create(level);
            if (mob == null) {
                continue;
            }
            mob.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
            mob.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.NATURAL, null);
            level.addFreshEntityWithPassengers(mob);
            count--;
        }
    }

    private static EntityType<? extends Mob> pick(RandomSource random, boolean night, double special) {
        if (random.nextDouble() >= special) {
            return EntityType.ZOMBIE;
        }
        int total = 0;
        for (int i = 1; i < POOL.size(); i++) {
            total += night ? POOL.get(i).night() : POOL.get(i).day();
        }
        int roll = random.nextInt(Math.max(1, total));
        for (int i = 1; i < POOL.size(); i++) {
            roll -= night ? POOL.get(i).night() : POOL.get(i).day();
            if (roll < 0) {
                return POOL.get(i).type().get();
            }
        }
        return EntityType.ZOMBIE;
    }
}
