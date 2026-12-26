package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Survivor;
import com.eygarxion.deadmeridian.network.RescueMarker;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.story.Story;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

public final class RescueEvents {
    private static final int CHECK = 1200;
    private static final float CHANCE = 0.03F;
    private static final long COOLDOWN = 72000L;
    private static final long GRACE = 48000L;
    private static final String CLOCK = "deadmeridian_rescue_clock";
    private static final long LIMIT = 2400L;
    private static final long TIMEOUT = 12000L;
    private static final double CAPTOR_RANGE = 20.0;

    public enum Scenario {
        CORNERED(Survivor.Act.COWER, new int[]{Bandit.TAUNT, Bandit.TAUNT, Bandit.GUARD}, new String[]{"evt_taunt", "evt_laugh", "evt_harass"},
                new String[]{"captive_plead", "captive_plead", "captive_resist"}),
        ROBBERY(Survivor.Act.SURRENDER, new int[]{Bandit.AIM, Bandit.TAUNT, Bandit.GUARD}, new String[]{"evt_rob", "evt_rob", "evt_laugh"},
                new String[]{"captive_plead", "captive_rob"}),
        CAPTIVE(Survivor.Act.TIED, new int[]{Bandit.GUARD, Bandit.TAUNT, Bandit.GUARD}, new String[]{"evt_sell", "evt_sell", "evt_taunt"},
                new String[]{"captive_plead", "captive_resist"}),
        HARASS(Survivor.Act.STRUGGLE, new int[]{Bandit.GRAB, Bandit.TAUNT, Bandit.TAUNT}, new String[]{"evt_harass", "evt_harass", "evt_laugh"},
                new String[]{"captive_resist", "captive_resist", "captive_plead"}),
        WOUNDED(Survivor.Act.HURT, new int[]{Bandit.TAUNT, Bandit.GUARD}, new String[]{"evt_wound", "evt_wound", "evt_laugh"},
                new String[]{"captive_wounded", "captive_plead"}),
        EXECUTION(Survivor.Act.BEG, new int[]{Bandit.AIM, Bandit.TAUNT, Bandit.GUARD}, new String[]{"evt_exec", "evt_exec", "evt_laugh"},
                new String[]{"captive_beg", "captive_beg", "captive_plead"}),
        BAIT(Survivor.Act.TIED, new int[]{Bandit.WATCH, Bandit.WATCH}, new String[]{"evt_bait"}, new String[]{"captive_help", "captive_plead"}),
        TRAP(Survivor.Act.COWER, new int[]{}, new String[]{}, new String[]{"captive_plead"});

        final Survivor.Act pose;
        final int[] roles;
        final String[] taunts;
        final String[] pleas;

        Scenario(Survivor.Act pose, int[] roles, String[] taunts, String[] pleas) {
            this.pose = pose;
            this.roles = roles;
            this.taunts = taunts;
            this.pleas = pleas;
        }
    }

    private static final class Event {
        int id;
        Scenario scenario;
        BlockPos pos;
        UUID victim;
        final List<UUID> captors = new ArrayList<>();
        UUID player;
        long started;
        long nextLine;
        long nextScream;
        long deadline = -1L;
        boolean noticed;
        boolean engaged;
        long reply = -1;
        boolean sprung;
        boolean zombies;
        long untieHint;
        long hearAt = -1L;
    }

    private static final Map<Integer, Event> EVENTS = new HashMap<>();
    private static int nextId = 1;

    private RescueEvents() {
    }

    @SubscribeEvent
    public static void onLevelTick(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD) {
            return;
        }
        long now = level.getGameTime();
        if (now % 20 == 0) {
            Iterator<Event> it = EVENTS.values().iterator();
            while (it.hasNext()) {
                Event e = it.next();
                if (tick(level, e, now)) {
                    marker(level, e, false);
                    it.remove();
                }
            }
        }
        if (now % CHECK != 0 || !level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) {
            return;
        }
        Clock clock = level.getDataStorage().computeIfAbsent(new SavedData.Factory<>(Clock::new, Clock::load), CLOCK);
        if (now < GRACE || clock.last >= 0 && now - clock.last < COOLDOWN || level.getRandom().nextFloat() >= CHANCE) {
            return;
        }
        List<ServerPlayer> players = level.players().stream().filter(RescueEvents::eligible).toList();
        if (!players.isEmpty() && start(players.get(level.getRandom().nextInt(players.size())))) {
            clock.last = now;
            clock.setDirty();
        }
    }

    private static final class Clock extends SavedData {
        private long last = -1L;

        private static Clock load(CompoundTag tag, HolderLookup.Provider registries) {
            Clock clock = new Clock();
            clock.last = tag.getLong("last");
            return clock;
        }

        @Override
        public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
            tag.putLong("last", last);
            return tag;
        }
    }

    private static boolean eligible(ServerPlayer player) {
        if (player.isCreative() || player.isSpectator() || !player.isAlive() || RaidManager.active(player)) {
            return false;
        }
        if (EVENTS.values().stream().anyMatch(e -> player.getUUID().equals(e.player))) {
            return false;
        }
        return player.getY() > player.level().getSeaLevel() - 12;
    }

    private static boolean start(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        RandomSource random = level.getRandom();
        Scenario scenario = pick(random);
        BlockPos pos = findSpot(level, player, random, 45, 70);
        if (pos == null) {
            return false;
        }
        Survivor victim = ModEntities.SURVIVOR.get().create(level);
        if (victim == null) {
            return false;
        }
        float yaw = wallFacing(level, pos, random);
        victim.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, yaw, 0.0F);
        victim.setYHeadRot(yaw);
        victim.setYBodyRot(yaw);
        victim.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.EVENT, null);
        victim.setCaptive(scenario.pose);
        level.addFreshEntity(victim);
        Event e = new Event();
        e.id = nextId++;
        e.scenario = scenario;
        e.pos = pos;
        e.victim = victim.getUUID();
        e.player = player.getUUID();
        e.started = level.getGameTime();
        e.nextLine = e.started + 40;
        e.nextScream = e.started;
        Bandit chief = null;
        for (int role : scenario.roles) {
            Bandit bandit = ModEntities.BANDIT.get().create(level);
            if (bandit == null) {
                continue;
            }
            double angle = random.nextDouble() * Math.PI * 2.0;
            double distance = role == Bandit.WATCH ? 10.0 : 2.5;
            BlockPos at = ground(level, BlockPos.containing(pos.getX() + Math.cos(angle) * distance, pos.getY(),
                    pos.getZ() + Math.sin(angle) * distance));
            bandit.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, random.nextFloat() * 360.0F, 0.0F);
            bandit.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
            if (chief == null) {
                chief = bandit;
            } else {
                bandit.join(chief);
            }
            if (role == Bandit.AIM && !bandit.armed()) {
                bandit.issueSidearm();
            }
            bandit.guard(victim, role);
            level.addFreshEntity(bandit);
            e.captors.add(bandit.getUUID());
        }
        EVENTS.put(e.id, e);
        marker(level, e, true);
        victim.speak("captive_help", 4.0F);
        e.nextScream = level.getGameTime() + 300;
        e.hearAt = level.getGameTime() + 60;
        return true;
    }

    private static Scenario pick(RandomSource random) {
        float roll = random.nextFloat();
        if (roll < 0.08F) {
            return Scenario.TRAP;
        }
        Scenario[] pool = {Scenario.CORNERED, Scenario.ROBBERY, Scenario.CAPTIVE, Scenario.HARASS, Scenario.WOUNDED, Scenario.EXECUTION,
                Scenario.BAIT};
        return pool[random.nextInt(pool.length)];
    }

    private static boolean tick(ServerLevel level, Event e, long now) {
        Entity found = level.getEntity(e.victim);
        ServerPlayer player = e.player == null ? null : level.getServer().getPlayerList().getPlayer(e.player);
        boolean loaded = level.isLoaded(e.pos);
        if (player != null && e.hearAt > 0 && now >= e.hearAt) {
            e.hearAt = -1L;
            PlayerVoices.say(player, "hear_help");
        }
        if (!(found instanceof Survivor victim) || !victim.isAlive()) {
            if (loaded || now - e.started > TIMEOUT) {
                if (player != null) {
                    player.sendSystemMessage(Component.translatable("message.deadmeridian.rescue.failed")
                            .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
                }
                return true;
            }
            return false;
        }
        if (victim.free()) {
            return true;
        }
        List<Bandit> captors = captors(level, e);
        double distance = player == null ? Double.MAX_VALUE : player.distanceTo(victim);
        if (now - e.started > LIMIT && !e.engaged && !captors.isEmpty()) {
            if (player != null) {
                player.sendSystemMessage(Component.translatable("message.deadmeridian.rescue.too_late")
                        .withStyle(ChatFormatting.RED, ChatFormatting.ITALIC));
            }
            if (distance > 48.0) {
                victim.discard();
                captors.forEach(Entity::discard);
            } else {
                victim.hurt(level.damageSources().mobAttack(captors.get(0)), 1000.0F);
            }
            return true;
        }
        if (distance < 48.0) {
            e.noticed = true;
        }
        if (!e.engaged && (captors.stream().anyMatch(b -> b.getTarget() != null) || distance < 7.0)) {
            e.engaged = true;
            captors.forEach(Bandit::provoke);
        }
        if (now - e.started > TIMEOUT && distance > 64.0) {
            victim.discard();
            captors.forEach(Entity::discard);
            return true;
        }
        if (e.scenario == Scenario.TRAP && !e.sprung && distance < 8.0 && player != null) {
            spring(level, e, victim, player);
            return true;
        }
        if (e.scenario == Scenario.BAIT && !e.zombies && distance < 50.0) {
            e.zombies = true;
            Hordes.summon(level, victim, 4, 16, 24);
        }
        if (e.scenario == Scenario.EXECUTION && !captors.isEmpty()) {
            if (e.deadline < 0 && distance < 40.0) {
                e.deadline = now + 1200;
            }
            if (e.deadline > 0 && now >= e.deadline && !e.engaged) {
                Bandit shooter = captors.get(0);
                shooter.speak("evt_exec_fire", 1.4F);
                victim.hurt(level.damageSources().mobAttack(shooter), 1000.0F);
                return false;
            }
        }
        if (captors.isEmpty()) {
            if (now >= e.untieHint && distance < 16.0) {
                e.untieHint = now + 200;
                victim.speak("untie", 1.0F);
            }
            return false;
        }
        if (distance > 26.0 && now >= e.nextScream) {
            e.nextScream = now + 300 + level.getRandom().nextInt(200);
            victim.speak("captive_help", 4.0F);
        }
        if (!e.engaged && now >= e.nextLine && distance < 40.0) {
            RandomSource random = level.getRandom();
            e.nextLine = now + 80 + random.nextInt(60);
            boolean banditTurn = e.scenario.taunts.length > 0 && (random.nextFloat() < 0.6F || e.scenario.pleas.length == 0);
            if (banditTurn) {
                Bandit speaker = captors.get(random.nextInt(captors.size()));
                String category = e.scenario.taunts[random.nextInt(e.scenario.taunts.length)];
                speaker.speak(category + random.nextInt(variants(category)), 2.2F);
                e.reply = e.scenario.pleas.length > 0 && random.nextFloat() < 0.7F ? now + 50 : -1;
            } else {
                victim.speak(e.scenario.pleas[random.nextInt(e.scenario.pleas.length)], 2.2F);
            }
        }
        if (!e.engaged && e.reply > 0 && now >= e.reply && distance < 40.0) {
            e.reply = -1;
            victim.speak(e.scenario.pleas[level.getRandom().nextInt(e.scenario.pleas.length)], 2.2F);
        }
        return false;
    }

    private static int variants(String category) {
        return switch (category) {
            case "evt_taunt" -> 5;
            case "evt_harass" -> 4;
            case "evt_exec" -> 4;
            case "evt_laugh" -> 2;
            default -> 3;
        };
    }

    private static void spring(ServerLevel level, Event e, Survivor victim, ServerPlayer player) {
        e.sprung = true;
        victim.setCaptive(Survivor.Act.NONE);
        victim.speak("trap", 1.3F);
        victim.addTag("deadmeridian.decoy");
        Vec3 away = victim.position().add(victim.position().subtract(player.position()).normalize().scale(20.0));
        victim.getNavigation().moveTo(away.x, away.y, away.z, 1.3);
        RandomSource random = level.getRandom();
        Bandit chief = null;
        for (int i = 0; i < 3; i++) {
            double angle = player.getYRot() * Mth.DEG_TO_RAD + Math.PI + (random.nextDouble() - 0.5) * 2.0;
            BlockPos at = ground(level, BlockPos.containing(player.getX() - Math.sin(angle) * 9.0, player.getY(),
                    player.getZ() + Math.cos(angle) * 9.0));
            Bandit bandit = ModEntities.BANDIT.get().create(level);
            if (bandit == null) {
                continue;
            }
            bandit.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0.0F, 0.0F);
            bandit.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.EVENT, null);
            if (chief == null) {
                chief = bandit;
                bandit.speak("evt_trap" + random.nextInt(2), 1.5F);
            } else {
                bandit.join(chief);
            }
            level.addFreshEntity(bandit);
            bandit.setTarget(player);
        }
        Later.run(level.getServer(), 240, () -> {
            if (victim.isAlive() && (level.getNearestPlayer(victim, 16.0) == null)) {
                victim.discard();
            }
        });
    }

    private static List<Bandit> captors(ServerLevel level, Event e) {
        List<Bandit> list = new ArrayList<>();
        e.captors.removeIf(id -> {
            Entity entity = level.getEntity(id);
            if (entity instanceof Bandit bandit && bandit.isAlive()) {
                list.add(bandit);
                return false;
            }
            return level.isLoaded(e.pos);
        });
        return list;
    }

    public static boolean captorsNear(Survivor victim) {
        return !victim.level().getEntitiesOfClass(Bandit.class, victim.getBoundingBox().inflate(CAPTOR_RANGE),
                b -> b.isAlive() && victim.getUUID().equals(b.captive())).isEmpty();
    }

    public static void resolved(Survivor victim, ServerPlayer player) {
        for (Bandit bandit : victim.level().getEntitiesOfClass(Bandit.class, victim.getBoundingBox().inflate(CAPTOR_RANGE * 2),
                b -> victim.getUUID().equals(b.captive()))) {
            bandit.release();
        }
        Iterator<Event> it = EVENTS.values().iterator();
        while (it.hasNext()) {
            Event e = it.next();
            if (victim.getUUID().equals(e.victim)) {
                marker((ServerLevel) victim.level(), e, false);
                it.remove();
            }
        }
        PlayerVoices.say(player, "rescued");
        Story.award(player, "rescue");
    }

    public static void failed(Survivor victim) {
        for (Bandit bandit : victim.level().getEntitiesOfClass(Bandit.class, victim.getBoundingBox().inflate(CAPTOR_RANGE * 2),
                b -> victim.getUUID().equals(b.captive()))) {
            bandit.release();
        }
    }

    private static void marker(ServerLevel level, Event e, boolean active) {
        ServerPlayer player = e.player == null ? null : level.getServer().getPlayerList().getPlayer(e.player);
        if (player != null) {
            PacketDistributor.sendToPlayer(player, new RescueMarker(e.id, e.pos, active));
        }
    }

    public static ItemStack reward(RandomSource random) {
        float roll = random.nextFloat();
        if (roll < 0.2F) {
            return new ItemStack(ModItems.BANDAGE.get(), 1 + random.nextInt(2));
        }
        if (roll < 0.34F) {
            return new ItemStack(ModItems.PAINKILLERS.get());
        }
        if (roll < 0.52F) {
            return new ItemStack(ModItems.SEALED_CANS.get(random.nextInt(ModItems.SEALED_CANS.size())).get(), 1 + random.nextInt(2));
        }
        if (roll < 0.62F) {
            return new ItemStack(ModItems.ENERGY_DRINK.get());
        }
        if (roll < 0.72F) {
            return new ItemStack(ModWeapons.GRENADE.get());
        }
        if (roll < 0.8F) {
            return new ItemStack(ModWeapons.PIPE_BOMB.get());
        }
        if (roll < 0.88F) {
            return new ItemStack(ModWeapons.MOLOTOV.get());
        }
        if (roll < 0.96F) {
            return new ItemStack(ModItems.FIRST_AID_KIT.get());
        }
        return new ItemStack(ModItems.ANTIDOTE.get());
    }

    private static BlockPos findSpot(ServerLevel level, ServerPlayer player, RandomSource random, int min, int max) {
        for (int attempt = 0; attempt < 24; attempt++) {
            double angle = random.nextDouble() * Math.PI * 2.0;
            double distance = min + random.nextDouble() * (max - min);
            int x = Mth.floor(player.getX() + Math.cos(angle) * distance);
            int z = Mth.floor(player.getZ() + Math.sin(angle) * distance);
            if (!level.hasChunkAt(new BlockPos(x, 0, z))) {
                continue;
            }
            BlockPos pos = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, new BlockPos(x, 0, z));
            if (!level.getFluidState(pos).isEmpty() || !level.getFluidState(pos.below()).isEmpty() || !level.getBlockState(pos.below()).isSolid()) {
                continue;
            }
            if (!flat(level, pos)) {
                continue;
            }
            if (!level.noCollision(EntityType.PLAYER.getSpawnAABB(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5))) {
                continue;
            }
            return pos;
        }
        return null;
    }

    private static boolean flat(ServerLevel level, BlockPos pos) {
        for (int dx = -3; dx <= 3; dx += 3) {
            for (int dz = -3; dz <= 3; dz += 3) {
                int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, pos.getX() + dx, pos.getZ() + dz);
                if (Math.abs(y - pos.getY()) > 2) {
                    return false;
                }
            }
        }
        return true;
    }

    private static BlockPos ground(ServerLevel level, BlockPos pos) {
        return level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, pos);
    }

    private static float wallFacing(ServerLevel level, BlockPos pos, RandomSource random) {
        for (Direction dir : Direction.Plane.HORIZONTAL) {
            if (level.getBlockState(pos.relative(dir)).isSolid()) {
                return dir.getOpposite().toYRot();
            }
        }
        return random.nextFloat() * 360.0F;
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        EVENTS.values().forEach(e -> {
            if (event.getEntity().getUUID().equals(e.player)) {
                e.player = null;
            }
        });
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        EVENTS.clear();
    }

    public static boolean decoy(Mob mob) {
        return mob.getTags().contains("deadmeridian.decoy");
    }
}
