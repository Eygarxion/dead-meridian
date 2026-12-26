package com.eygarxion.deadmeridian.story;

import com.eygarxion.deadmeridian.entity.BlindZombie;
import com.eygarxion.deadmeridian.entity.Crawler;
import com.eygarxion.deadmeridian.entity.Runaway;
import com.eygarxion.deadmeridian.entity.Screamer;
import com.eygarxion.deadmeridian.entity.Snare;
import com.eygarxion.deadmeridian.entity.Spitter;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

public final class StoryChallenges {
    private static final String BLIND_HIT = "deadmeridian_hit";
    private static final Set<UUID> STENCH = new HashSet<>();
    private static final Map<UUID, Long> POUNCED = new HashMap<>();

    private StoryChallenges() {
    }

    public static void pounced(LivingEntity target) {
        if (target instanceof ServerPlayer player) {
            POUNCED.put(player.getUUID(), player.serverLevel().getGameTime() + Runaway.PIN_TICKS + 60);
        }
    }

    @SubscribeEvent
    public static void onEffectAdded(MobEffectEvent.Added event) {
        if (event.getEntity() instanceof ServerPlayer player && event.getEffectInstance().is(ModEffects.STENCH)) {
            STENCH.add(player.getUUID());
        }
    }

    @SubscribeEvent
    public static void onEffectExpired(MobEffectEvent.Expired event) {
        if (event.getEntity() instanceof ServerPlayer player && event.getEffectInstance() != null && event.getEffectInstance().is(ModEffects.STENCH)
                && STENCH.remove(player.getUUID()) && player.isAlive()) {
            Story.award(player, "challenge_stench");
        }
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 3) {
            return;
        }
        Long due = POUNCED.get(player.getUUID());
        if (due != null && player.serverLevel().getGameTime() >= due) {
            POUNCED.remove(player.getUUID());
            if (player.isAlive()) {
                Story.award(player, "challenge_pounce");
            }
        }
    }

    @SubscribeEvent
    public static void onDamage(LivingDamageEvent.Pre event) {
        LivingEntity victim = event.getEntity();
        if (victim instanceof ServerPlayer player && event.getSource().getEntity() instanceof BlindZombie blind) {
            blind.getPersistentData().putBoolean(BLIND_HIT + player.getUUID(), true);
        }
        if (victim instanceof Snare snare && event.getSource().getEntity() instanceof ServerPlayer player
                && snare.getHealth() >= snare.getMaxHealth() - 0.01F && event.getNewDamage() >= snare.getHealth()) {
            Story.award(player, "challenge_snare");
        }
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        LivingEntity dead = event.getEntity();
        if (dead instanceof ServerPlayer player) {
            STENCH.remove(player.getUUID());
            POUNCED.remove(player.getUUID());
            return;
        }
        if (!(event.getSource().getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (dead instanceof Screamer screamer && !screamer.screamed()) {
            Story.award(player, "challenge_screamer");
        } else if (dead instanceof BlindZombie blind && !blind.getPersistentData().getBoolean(BLIND_HIT + player.getUUID())) {
            Story.award(player, "challenge_blind");
        } else if (dead instanceof Crawler && player.getMainHandItem().is(ModWeapons.SLEDGEHAMMER.get())) {
            Story.award(player, "challenge_crawler");
        } else if (dead instanceof Spitter && player.distanceTo(dead) >= 24.0F) {
            Story.award(player, "challenge_spitter");
        }
    }
}
