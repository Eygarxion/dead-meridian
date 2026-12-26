package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.network.PlayerSpeech;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public final class PlayerVoices {
    private static final long COOLDOWN = 600L;
    private static final long LOW_HEALTH_COOLDOWN = 2400L;
    private static final Map<UUID, Map<String, Long>> LAST = new HashMap<>();
    private static final Map<UUID, Long> LOW = new HashMap<>();

    private PlayerVoices() {
    }

    public static void say(ServerPlayer player, String key) {
        long now = player.serverLevel().getGameTime();
        Map<String, Long> times = LAST.computeIfAbsent(player.getUUID(), id -> new HashMap<>());
        if (now - times.getOrDefault(key, -COOLDOWN) < COOLDOWN) {
            return;
        }
        times.put(key, now);
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new PlayerSpeech(player.getId(), key));
    }

    public static void sayLater(ServerPlayer player, String key, int ticks) {
        Later.run(player.server, ticks, () -> {
            if (player.isAlive() && !player.hasDisconnected()) {
                say(player, key);
            }
        });
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 0 || player.isCreative() || player.isSpectator()
                || !player.isAlive()) {
            return;
        }
        long now = player.serverLevel().getGameTime();
        if (player.getHealth() <= player.getMaxHealth() * 0.25F && now
                - LOW.getOrDefault(player.getUUID(), -LOW_HEALTH_COOLDOWN) > LOW_HEALTH_COOLDOWN) {
            LOW.put(player.getUUID(), now);
            say(player, "low_health");
        }
        if (player.getFoodData().getFoodLevel() <= 4 && player.tickCount % 1200 == 0) {
            say(player, "hungry");
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        LAST.remove(event.getEntity().getUUID());
        LOW.remove(event.getEntity().getUUID());
    }
}
