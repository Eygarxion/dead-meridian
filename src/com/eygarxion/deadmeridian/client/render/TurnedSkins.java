package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.entity.Turned;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.resources.DefaultPlayerSkin;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.world.level.block.entity.SkullBlockEntity;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;

public final class TurnedSkins {
    private static final UUID FALLBACK = new UUID(0L, 0L);
    private static final Map<UUID, PlayerSkin> LOADED = new ConcurrentHashMap<>();
    private static final Map<UUID, Boolean> REQUESTED = new ConcurrentHashMap<>();

    private TurnedSkins() {
    }

    public static PlayerSkin get(Turned turned) {
        UUID id = turned.getProfileId().orElse(FALLBACK);
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.getConnection() != null) {
            PlayerInfo online = minecraft.getConnection().getPlayerInfo(id);
            if (online != null) {
                return online.getSkin();
            }
        }
        PlayerSkin loaded = LOADED.get(id);
        if (loaded != null) {
            return loaded;
        }
        if (!id.equals(FALLBACK) && REQUESTED.putIfAbsent(id, Boolean.TRUE) == null) {
            SkullBlockEntity.fetchGameProfile(id)
                    .thenCompose(profile -> profile.map(p -> minecraft.getSkinManager().getOrLoad(p))
                            .orElseGet(() -> CompletableFuture.completedFuture(DefaultPlayerSkin.get(id))))
                    .thenAccept(skin -> LOADED.put(id, skin));
        }
        return DefaultPlayerSkin.get(id);
    }
}
