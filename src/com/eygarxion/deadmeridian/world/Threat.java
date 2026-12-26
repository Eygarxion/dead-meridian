package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.population.PopulationConfig;
import com.mojang.brigadier.CommandDispatcher;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public final class Threat {
    private static final double NEAR = 128.0;
    private static final double BOSS_CREDIT = 64.0;
    private static final int REFRESH = 100;
    private static final Map<UUID, Cached> CACHE = new HashMap<>();

    private record Cached(float value, long at) {
    }

    private Threat() {
    }

    public static boolean enabled() {
        return ProgressionConfig.ENABLED.get();
    }

    public static int streak(ServerPlayer player) {
        return player.getStats().getValue(Stats.CUSTOM.get(Stats.TIME_SINCE_DEATH)) / 24000;
    }

    public static double points(ServerPlayer player) {
        double points = DayEscalation.day(player.level()) * ProgressionConfig.DAY_WEIGHT.get();
        points += Math.min(streak(player), ProgressionConfig.STREAK_CAP.get()) * ProgressionConfig.STREAK_WEIGHT.get();
        points += Math.min(player.getData(ModAttachments.RAIDS_SURVIVED), ProgressionConfig.RAID_CAP.get()) * ProgressionConfig.RAID_WEIGHT.get();
        points += Math.min(player.getData(ModAttachments.BOSSES_KILLED), ProgressionConfig.BOSS_CAP.get()) * ProgressionConfig.BOSS_WEIGHT.get();
        return points;
    }

    public static float of(ServerPlayer player) {
        long now = player.level().getGameTime();
        Cached cached = CACHE.get(player.getUUID());
        if (cached != null && now - cached.at() < REFRESH && now >= cached.at()) {
            return cached.value();
        }
        float value = (float) Mth.clamp(points(player) / ProgressionConfig.FULL_POINTS.get(), 0.0, 1.0);
        CACHE.put(player.getUUID(), new Cached(value, now));
        return value;
    }

    public static float world(Level level) {
        if (!enabled()) {
            return Math.min(1.0F, (float) DayEscalation.day(level) / PopulationConfig.FULL_DAY.get());
        }
        return (float) Mth.clamp(DayEscalation.day(level) * ProgressionConfig.DAY_WEIGHT.get() / ProgressionConfig.FULL_POINTS.get(), 0.0, 1.0);
    }

    public static float near(Level level, Vec3 pos) {
        if (!enabled() || !(level instanceof ServerLevel)) {
            return world(level);
        }
        Player player = level.getNearestPlayer(pos.x, pos.y, pos.z, NEAR, p -> p instanceof ServerPlayer && !p.isSpectator());
        return player instanceof ServerPlayer sp ? of(sp) : world(level);
    }

    private static double blend(double early, double late, float threat) {
        return early + (late - early) * threat;
    }

    public static double noise(ServerPlayer player) {
        return enabled() ? blend(ProgressionConfig.NOISE_EARLY.get(), ProgressionConfig.NOISE_LATE.get(), of(player)) : 1.0;
    }

    public static double blood(LivingEntity mob) {
        return enabled() ? blend(ProgressionConfig.BLOOD_EARLY.get(), ProgressionConfig.BLOOD_LATE.get(), near(mob.level(), mob.position())) : 1.0;
    }

    public static double obstacle(LivingEntity mob) {
        return enabled() ? blend(ProgressionConfig.OBSTACLE_EARLY.get(), ProgressionConfig.OBSTACLE_LATE.get(), near(mob.level(), mob.position()))
                : 1.0;
    }

    public static double wire(LivingEntity mob) {
        return enabled() ? blend(ProgressionConfig.WIRE_EARLY.get(), ProgressionConfig.WIRE_LATE.get(), near(mob.level(), mob.position())) : 1.0;
    }

    public static void raidSurvived(ServerPlayer player) {
        player.setData(ModAttachments.RAIDS_SURVIVED, player.getData(ModAttachments.RAIDS_SURVIVED) + 1);
        CACHE.remove(player.getUUID());
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        LivingEntity dead = event.getEntity();
        if (dead.level().isClientSide()) {
            return;
        }
        if (dead instanceof ServerPlayer player) {
            CACHE.remove(player.getUUID());
            return;
        }
        if (!dead.getType().is(ModTags.BOSSES) || RaidManager.raidBoss(dead) || !(dead.level() instanceof ServerLevel level)) {
            return;
        }
        for (ServerPlayer player : level.players()) {
            if (!player.isSpectator() && player.distanceToSqr(dead) < BOSS_CREDIT * BOSS_CREDIT) {
                player.setData(ModAttachments.BOSSES_KILLED, player.getData(ModAttachments.BOSSES_KILLED) + 1);
                CACHE.remove(player.getUUID());
            }
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        CACHE.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onCommands(RegisterCommandsEvent event) {
        CommandDispatcher<CommandSourceStack> dispatcher = event.getDispatcher();
        dispatcher.register(Commands.literal("threat").executes(context -> {
            ServerPlayer player = context.getSource().getPlayerOrException();
            CACHE.remove(player.getUUID());
            int percent = Math.round(of(player) * 100.0F);
            context.getSource().sendSuccess(() -> Component.translatable("message.deadmeridian.threat", percent,
                    DayEscalation.day(player.level()) + 1, streak(player), player.getData(ModAttachments.RAIDS_SURVIVED),
                    player.getData(ModAttachments.BOSSES_KILLED)).withStyle(ChatFormatting.GOLD), false);
            return percent;
        }));
    }
}
