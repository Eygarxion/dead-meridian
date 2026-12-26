package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.RaidSignal;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import com.eygarxion.deadmeridian.world.population.Populations;
import com.eygarxion.deadmeridian.world.raid.RaidConfig;
import com.eygarxion.deadmeridian.world.raid.RaidRules;
import com.mojang.logging.LogUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.CanPlayerSleepEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Supplier;

public final class RaidManager {
    public static final String TAG = "deadmeridian_raider";
    public static final String BOSS_TAG = "deadmeridian_raid_boss";
    private static final ResourceLocation RAID_HEALTH = DeadMeridian.id("raid_health");
    private static final ResourceLocation RAID_DAMAGE = DeadMeridian.id("raid_damage");
    private static final int MINUTE = 20 * 60;
    private static final int CLOCK = 20;
    private static final int RADIO_LEAD = MINUTE;
    private static final int POSTPONE = MINUTE * 3;
    private static final int FIRST_ARRIVAL = 140;
    private static final int RETARGET = 100;
    private static final int ABANDON = 20 * 60;
    private static final int LONGEST = 20 * 60 * 12;
    private static final int SPAWN_MIN = 26;
    private static final int SPAWN_MAX = 44;
    private static final double CROWD_RADIUS = 96.0;
    private static final double ENGAGE = 160.0;
    private static final double DISPERSE_CLEAR = 48.0;
    private static final int DISPERSE_CHECK = 40;
    private static final org.slf4j.Logger LOGGER = LogUtils.getLogger();

    private static final Map<String, Supplier<? extends EntityType<? extends Mob>>> SPECIALS = Map.of(
            "runner", ModEntities.RUNNER, "crawler", ModEntities.CRAWLER, "blind", ModEntities.BLIND, "spitter", ModEntities.SPITTER,
            "swollen", ModEntities.SWOLLEN, "prowler", ModEntities.PROWLER, "snare", ModEntities.SNARE, "screamer", ModEntities.SCREAMER);
    private static final Map<String, Supplier<? extends EntityType<? extends Mob>>> BOSSES = Map.of(
            "bulwark", ModEntities.BULWARK, "meltdown", ModEntities.MELTDOWN, "abomination", ModEntities.ABOMINATION,
            "drifter", ModEntities.DRIFTER, "runaway", ModEntities.RUNAWAY);

    private static final List<Raid> RAIDS = new ArrayList<>();
    private static final Map<UUID, Raid> BY_PLAYER = new HashMap<>();
    private static final List<Mob> DISPERSING = new ArrayList<>();

    private static final class Raid {
        final ServerLevel level;
        final RaidRules.Plan plan;
        final Set<UUID> members = new LinkedHashSet<>();
        final List<Mob> raiders = new ArrayList<>();
        final ServerBossEvent bar = new ServerBossEvent(Component.empty(),
                BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.NOTCHED_10);
        final long start;
        Vec3 center;
        final int activeCap;
        int spawned;
        long nextArrival;
        long lonely;
        boolean bossSent;

        Raid(ServerLevel level, RaidRules.Plan plan, long start) {
            this.level = level;
            this.plan = plan;
            this.start = start;
            this.nextArrival = start + FIRST_ARRIVAL;
            this.activeCap = Math.max(1, (int) Math.round(RaidConfig.ACTIVE_CAP.get() * plan.scale()));
        }

        int alive() {
            return raiders.size();
        }

        int remaining() {
            int pendingBoss = plan.kind() == RaidRules.Kind.BOSS && !bossSent ? 1 : 0;
            return Math.max(0, plan.total() - spawned) + raiders.size() + pendingBoss;
        }

        int size() {
            return plan.total() + (plan.kind() == RaidRules.Kind.BOSS ? 1 : 0);
        }
    }

    private RaidManager() {
    }

    public static int night(ServerLevel level) {
        return (int) (level.getDayTime() / 24000L) + 1;
    }

    private static boolean raidDimension(ServerLevel level) {
        return RaidConfig.DIMENSIONS.get().contains(level.dimension().location().toString());
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !raidDimension(level)) {
            return;
        }
        if (level.getGameTime() % CLOCK == 0) {
            clock(level);
        }
        RAIDS.removeIf(raid -> raid.level == level && tick(raid));
    }

    private static void clock(ServerLevel level) {
        if (!RaidConfig.ENABLED.get() || level.getDifficulty() == Difficulty.PEACEFUL || level.getDayTime() < RaidConfig.START_TIME.get()) {
            return;
        }
        RaidData data = RaidData.get(level);
        RandomSource random = level.getRandom();
        long now = level.getGameTime();
        if (data.next() < 0) {
            data.schedule(now + wait(random, RaidConfig.FIRST_MIN.get(), RaidConfig.FIRST_MAX.get()));
            return;
        }
        if (now < data.next()) {
            if (data.next() - now <= RADIO_LEAD) {
                radio(level, data, (int) (data.next() - now) / 20);
            }
            return;
        }
        List<List<ServerPlayer>> groups = groups(eligible(level));
        if (groups.isEmpty()) {
            data.schedule(now + POSTPONE);
            return;
        }
        int night = night(level);
        RaidRules.Tier tier = RaidRules.tier(RaidConfig.tiers(), night);
        if (tier == null) {
            tier = RaidConfig.tiers().get(0);
        }
        boolean boss = data.bossDue(RaidRules.bossEvery(night));
        StringBuilder summary = new StringBuilder("day ").append(night).append(':');
        for (List<ServerPlayer> group : groups) {
            if (RAIDS.stream().filter(r -> r.level == level).count() >= RaidConfig.MAX_RAIDS.get()) {
                summary.append(" [limit]");
                continue;
            }
            RaidRules.Kind kind = boss ? RaidRules.Kind.BOSS : RaidRules.pick(tier, random.nextDouble() * (1.0 - tier.share(RaidRules.Kind.BOSS)));
            RaidRules.Plan plan = RaidRules.plan(tier, night, kind, group.size(), RaidConfig.groupScale(), random::nextDouble);
            begin(level, group, plan);
            summary.append(" [").append(kind.name().toLowerCase(Locale.ROOT)).append(' ').append(plan.total()).append(']');
        }
        data.schedule(now + interval(random, night));
        LOGGER.info("Dead Meridian raid {}", summary);
    }

    private static void radio(ServerLevel level, RaidData data, int seconds) {
        for (ServerPlayer player : eligible(level)) {
            if (!player.getData(ModAttachments.ACCESSORIES).has(ModItems.MILITARY_RADIO.get()) || !data.warn(player.getUUID())) {
                continue;
            }
            String line = data.bossNext(RaidRules.bossEvery(night(level))) ? "boss" : String.valueOf(level.getRandom().nextInt(3));
            player.sendSystemMessage(Component.translatable("message.deadmeridian.radio.raid." + line, Math.max(1, seconds))
                    .withStyle(ChatFormatting.DARK_GREEN));
            level.playSound(null, player.blockPosition(), SoundEvents.NOTE_BLOCK_BIT.value(), SoundSource.PLAYERS, 0.8F, 0.7F);
            level.playSound(null, player.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 0.4F, 1.8F);
        }
    }

    private static long interval(RandomSource random, int day) {
        int min = Math.min(RaidConfig.INTERVAL_MIN.get(), RaidConfig.INTERVAL_MAX.get());
        int max = Math.max(RaidConfig.INTERVAL_MIN.get(), RaidConfig.INTERVAL_MAX.get());
        int half = (max - min) / 2;
        int low = max - half - (int) Math.round((max - min - half) * RaidRules.pressure(day));
        return wait(random, low, low + half);
    }

    private static long wait(RandomSource random, int min, int max) {
        int low = Math.min(min, max) * MINUTE;
        int high = Math.max(min, max) * MINUTE;
        return low + random.nextInt(high - low + 1);
    }

    @SubscribeEvent
    public static void onSleep(CanPlayerSleepEvent event) {
        if (BY_PLAYER.containsKey(event.getEntity().getUUID())) {
            event.setProblem(Player.BedSleepingProblem.NOT_SAFE);
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onBossDeath(LivingDeathEvent event) {
        if (raidBoss(event.getEntity()) && !event.getEntity().level().isClientSide()) {
            event.getEntity().spawnAtLocation(ModItems.SECOND_CHANCE.get());
        }
    }

    private static List<ServerPlayer> eligible(ServerLevel level) {
        SafeZones zones = SafeZones.get(level);
        return level.players().stream()
                .filter(p -> p.isAlive() && !p.isCreative() && !p.isSpectator() && !BY_PLAYER.containsKey(p.getUUID()))
                .filter(p -> zones.at(p.blockPosition()) == null)
                .toList();
    }

    private static List<List<ServerPlayer>> groups(List<ServerPlayer> players) {
        double[] xs = new double[players.size()];
        double[] zs = new double[players.size()];
        for (int i = 0; i < players.size(); i++) {
            xs[i] = players.get(i).getX();
            zs[i] = players.get(i).getZ();
        }
        List<List<ServerPlayer>> groups = new ArrayList<>();
        for (List<Integer> indices : RaidRules.groups(xs, zs, RaidConfig.GROUP_DISTANCE.get())) {
            groups.add(indices.stream().map(players::get).toList());
        }
        return groups;
    }

    public static boolean active(ServerPlayer player) {
        return BY_PLAYER.containsKey(player.getUUID());
    }

    public static int room(LivingEntity target) {
        Raid raid = target instanceof Player player ? BY_PLAYER.get(player.getUUID()) : null;
        return raid == null ? Integer.MAX_VALUE : Math.max(0, raid.activeCap - raid.alive());
    }

    private static void begin(ServerLevel level, List<ServerPlayer> group, RaidRules.Plan plan) {
        Raid raid = new Raid(level, plan, level.getGameTime());
        raid.center = group.get(0).position();
        RAIDS.add(raid);
        int line = level.getRandom().nextInt(4);
        for (ServerPlayer player : group) {
            raid.members.add(player.getUUID());
            BY_PLAYER.put(player.getUUID(), raid);
            PlayerVoices.sayLater(player, "horde", 60);
            player.sendSystemMessage(Component.translatable("message.deadmeridian.raid.start." + line)
                    .withStyle(ChatFormatting.DARK_RED, ChatFormatting.BOLD));
        }
    }

    private static List<ServerPlayer> present(Raid raid) {
        List<ServerPlayer> present = new ArrayList<>();
        for (UUID id : raid.members) {
            ServerPlayer player = raid.level.getServer().getPlayerList().getPlayer(id);
            if (player != null && player.level() == raid.level && player.isAlive() && !player.isSpectator()
                    && player.position().distanceToSqr(raid.center) < ENGAGE * ENGAGE) {
                present.add(player);
            }
        }
        return present;
    }

    private static void updateBar(Raid raid, List<ServerPlayer> present) {
        int remaining = raid.remaining();
        raid.bar.setName(Component.translatable("bossbar.deadmeridian.raid", remaining));
        raid.bar.setProgress(Math.min(1.0F, remaining / (float) Math.max(1, raid.size())));
        for (ServerPlayer player : new ArrayList<>(raid.bar.getPlayers())) {
            if (!present.contains(player)) {
                raid.bar.removePlayer(player);
                PacketDistributor.sendToPlayer(player, new RaidSignal(RaidSignal.END));
            }
        }
        for (ServerPlayer player : present) {
            if (!raid.bar.getPlayers().contains(player)) {
                raid.bar.addPlayer(player);
                PacketDistributor.sendToPlayer(player, new RaidSignal(RaidSignal.START));
            }
        }
    }

    private static boolean tick(Raid raid) {
        ServerLevel level = raid.level;
        long now = level.getGameTime();
        raid.raiders.removeIf(mob -> !mob.isAlive() || mob.isRemoved());
        List<ServerPlayer> present = present(raid);
        raid.lonely = present.isEmpty() ? raid.lonely + 1 : 0;
        if ((now - raid.start) % 10 == 0) {
            updateBar(raid, present);
        }
        boolean expired = now - raid.start > LONGEST;
        boolean done = raid.spawned >= raid.plan.total() && raid.raiders.isEmpty() && (raid.plan.kind() != RaidRules.Kind.BOSS || raid.bossSent);
        if (expired || done || raid.lonely > ABANDON) {
            finish(raid, done || expired, false);
            return true;
        }
        if (present.isEmpty()) {
            return false;
        }
        if (now >= raid.nextArrival) {
            raid.nextArrival = now + RaidConfig.PULSE_TICKS.get();
            ServerPlayer anchor = present.get(level.getRandom().nextInt(present.size()));
            raid.center = anchor.position();
            arrive(raid, anchor);
        }
        if ((now - raid.start) % RETARGET == 0) {
            for (Mob mob : raid.raiders) {
                if (mob.getTarget() == null || !mob.getTarget().isAlive()) {
                    mob.setTarget(nearest(mob, present));
                }
            }
        }
        return false;
    }

    private static ServerPlayer nearest(Mob mob, List<ServerPlayer> players) {
        ServerPlayer best = null;
        double distance = Double.MAX_VALUE;
        for (ServerPlayer player : players) {
            double d = mob.distanceToSqr(player);
            if (d < distance) {
                distance = d;
                best = player;
            }
        }
        return best;
    }

    private static void arrive(Raid raid, ServerPlayer anchor) {
        ServerLevel level = raid.level;
        RandomSource random = level.getRandom();
        double angle = random.nextDouble() * Math.PI * 2.0;
        if (raid.plan.kind() == RaidRules.Kind.BOSS && !raid.bossSent && raid.spawned > 0) {
            List<String> pool = RaidConfig.bossPool();
            raid.bossSent = true;
            if (!pool.isEmpty() && spawn(raid, anchor, BOSSES.get(pool.get(random.nextInt(pool.size()))).get(), angle, true)) {
                for (UUID id : raid.members) {
                    ServerPlayer member = level.getServer().getPlayerList().getPlayer(id);
                    if (member != null) {
                        member.sendSystemMessage(Component.translatable("message.deadmeridian.raid.boss")
                                .withStyle(ChatFormatting.RED, ChatFormatting.ITALIC));
                    }
                }
            }
        }
        int room = Math.min(raid.activeCap - raid.alive(), Math.min(RaidConfig.PULSE_SIZE.get(), raid.plan.total() - raid.spawned));
        int worldRoom = PopulationConfig.WORLD_CAP.get() - Populations.zombiesLoaded();
        int crowd = level.getEntitiesOfClass(Mob.class, anchor.getBoundingBox().inflate(CROWD_RADIUS),
                m -> m.isAlive() && m.getType().is(ModTags.ZOMBIES)).size();
        room = Math.min(room, Math.min(worldRoom, PopulationConfig.PLAYER_CAP.get() - crowd));
        Map<String, Integer> weights = RaidConfig.specialWeights();
        int total = weights.values().stream().mapToInt(Integer::intValue).sum();
        for (int i = 0; i < room; i++) {
            EntityType<? extends Mob> type = EntityType.ZOMBIE;
            if (total > 0 && random.nextDouble() < raid.plan.tier().specials()) {
                int roll = random.nextInt(total);
                for (Map.Entry<String, Integer> entry : weights.entrySet()) {
                    roll -= entry.getValue();
                    if (roll < 0) {
                        type = SPECIALS.get(entry.getKey()).get();
                        break;
                    }
                }
            }
            if (spawn(raid, anchor, type, angle, false)) {
                raid.spawned++;
            }
        }
    }

    private static boolean spawn(Raid raid, ServerPlayer anchor, EntityType<? extends Mob> type, double angle, boolean boss) {
        ServerLevel level = raid.level;
        RandomSource random = level.getRandom();
        SafeZones zones = SafeZones.get(level);
        int margin = RaidConfig.SAFE_ZONE_MARGIN.get();
        BlockPos pos = null;
        for (int attempt = 0; attempt < 8 && pos == null; attempt++) {
            double spread = angle + (random.nextDouble() - 0.5) * 1.6;
            double distance = SPAWN_MIN + random.nextDouble() * (SPAWN_MAX - SPAWN_MIN);
            double x = anchor.getX() + Math.cos(spread) * distance;
            double z = anchor.getZ() + Math.sin(spread) * distance;
            if (!zones.inside(x, z, margin)) {
                pos = Hordes.findSpotNear(level, type, BlockPos.containing(x, anchor.getY(), z));
            }
        }
        if (pos == null) {
            return false;
        }
        Mob mob = type.create(level);
        if (mob == null) {
            return false;
        }
        mob.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
        mob.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.EVENT, null);
        mob.addTag(TAG);
        if (boss) {
            mob.addTag(BOSS_TAG);
            modify(mob, Attributes.MAX_HEALTH, RAID_HEALTH, RaidConfig.BOSS_HEALTH.get() - 1.0, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        } else {
            modify(mob, Attributes.MAX_HEALTH, RAID_HEALTH, raid.plan.tier().health(), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
            modify(mob, Attributes.ATTACK_DAMAGE, RAID_DAMAGE, raid.plan.tier().damage(), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        }
        mob.setHealth(mob.getMaxHealth());
        mob.setPersistenceRequired();
        mob.setTarget(anchor);
        level.addFreshEntityWithPassengers(mob);
        raid.raiders.add(mob);
        return true;
    }

    private static void modify(Mob mob, Holder<Attribute> attribute, ResourceLocation id, double amount, AttributeModifier.Operation operation) {
        AttributeInstance instance = mob.getAttribute(attribute);
        if (instance != null && amount != 0.0 && !instance.hasModifier(id)) {
            instance.addPermanentModifier(new AttributeModifier(id, amount, operation));
        }
    }

    public static boolean raidBoss(Entity entity) {
        return entity != null && entity.getTags().contains(BOSS_TAG);
    }

    @SubscribeEvent
    public static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (raidBoss(event.getSource().getEntity()) || raidBoss(event.getSource().getDirectEntity())) {
            event.setAmount(event.getAmount() * RaidConfig.BOSS_DAMAGE.get().floatValue());
        }
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        RAIDS.forEach(raid -> raid.bar.removeAllPlayers());
        RAIDS.clear();
        BY_PLAYER.clear();
        DISPERSING.clear();
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        Raid raid = BY_PLAYER.get(player.getUUID());
        if (raid == null) {
            return;
        }
        if (raid.bar.getPlayers().contains(player)) {
            raid.bar.removePlayer(player);
            PacketDistributor.sendToPlayer(player, new RaidSignal(RaidSignal.END));
        }
        if (present(raid).stream().noneMatch(p -> p != player)) {
            finish(raid, false, true);
            RAIDS.remove(raid);
        }
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.loadedFromDisk() && !event.getLevel().isClientSide() && event.getEntity() instanceof Mob mob && mob.getTags().contains(TAG)
                && RAIDS.stream().noneMatch(r -> r.raiders.contains(mob))) {
            DISPERSING.add(mob);
        }
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        if (DISPERSING.isEmpty() || event.getServer().getTickCount() % DISPERSE_CHECK != 0) {
            return;
        }
        DISPERSING.removeIf(mob -> {
            if (!mob.isAlive() || mob.isRemoved()) {
                return true;
            }
            if (mob.level() instanceof ServerLevel level && unseen(level, mob)) {
                mob.discard();
                return true;
            }
            return false;
        });
    }

    private static boolean unseen(ServerLevel level, Mob mob) {
        for (ServerPlayer player : level.players()) {
            if (player.isSpectator()) {
                continue;
            }
            double distance = player.distanceToSqr(mob);
            if (distance < DISPERSE_CLEAR * DISPERSE_CLEAR || distance < 128.0 * 128.0 && player.hasLineOfSight(mob)) {
                return false;
            }
        }
        return true;
    }

    private static void finish(Raid raid, boolean survived, boolean lost) {
        for (UUID id : raid.members) {
            BY_PLAYER.remove(id, raid);
            ServerPlayer player = raid.level.getServer().getPlayerList().getPlayer(id);
            if (player != null) {
                PacketDistributor.sendToPlayer(player, new RaidSignal(RaidSignal.END));
                if (survived && !lost) {
                    Threat.raidSurvived(player);
                }
                if (survived || lost) {
                    player.sendSystemMessage(Component.translatable(lost ? "message.deadmeridian.raid.lost" : "message.deadmeridian.raid.end")
                            .withStyle(lost ? ChatFormatting.DARK_RED : ChatFormatting.GRAY, ChatFormatting.ITALIC));
                }
            }
        }
        raid.members.clear();
        raid.bar.removeAllPlayers();
        raid.raiders.removeIf(mob -> !mob.isAlive() || mob.isRemoved());
        DISPERSING.addAll(raid.raiders);
        raid.raiders.clear();
    }
}
