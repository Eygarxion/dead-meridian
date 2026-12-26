package com.eygarxion.deadmeridian.world;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public final class NoiseEvents {
    private static final Map<UUID, long[]> LAST = new HashMap<>();
    private static final int SPRINT = 0;
    private static final int BREAK = 1;
    private static final int PLACE = 2;
    private static final int MELEE = 3;

    private NoiseEvents() {
    }

    @SubscribeEvent
    public static void onExplosion(ExplosionEvent.Detonate event) {
        if (event.getLevel() instanceof ServerLevel level) {
            LivingEntity source = event.getExplosion().getIndirectSourceEntity();
            Noise.emit(level, event.getExplosion().center(), NoiseConfig.EXPLOSION.get(), source);
        }
    }

    @SubscribeEvent
    public static void onBreak(BlockEvent.BreakEvent event) {
        if (event.getPlayer() instanceof ServerPlayer player) {
            make(player, BREAK, NoiseConfig.BLOCK_BREAK, Vec3.atCenterOf(event.getPos()));
        }
    }

    @SubscribeEvent
    public static void onPlace(BlockEvent.EntityPlaceEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            make(player, PLACE, NoiseConfig.BLOCK_PLACE, Vec3.atCenterOf(event.getPos()));
        }
    }

    @SubscribeEvent
    public static void onAttack(AttackEntityEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            make(player, MELEE, NoiseConfig.MELEE, player.position());
        }
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer player && player.tickCount % 20 == 0 && player.isSprinting() && player.onGround()) {
            make(player, SPRINT, NoiseConfig.SPRINT, player.position());
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        LAST.remove(event.getEntity().getUUID());
    }

    private static void make(ServerPlayer player, int kind, ModConfigSpec.DoubleValue radius, Vec3 pos) {
        double value = radius.get();
        if (value <= 0.0 || player.isCreative() || player.isSpectator()) {
            return;
        }
        long now = player.serverLevel().getGameTime();
        long[] last = LAST.computeIfAbsent(player.getUUID(), id -> new long[]{-1000L, -1000L, -1000L, -1000L});
        if (now - last[kind] < NoiseConfig.PLAYER_COOLDOWN.get()) {
            return;
        }
        last[kind] = now;
        Noise.emit(player.serverLevel(), pos, value, player);
    }
}
