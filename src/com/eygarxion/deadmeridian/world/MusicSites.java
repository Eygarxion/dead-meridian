package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.SiteMusic;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;


public final class MusicSites {
    private static final TagKey<Structure> SITES = TagKey.create(Registries.STRUCTURE, DeadMeridian.id("music_sites"));
    private static final Set<UUID> INSIDE = new HashSet<>();

    private MusicSites() {
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 40 != 0) {
            return;
        }
        ServerLevel level = player.serverLevel();
        boolean inside = level.structureManager().getStructureWithPieceAt(player.blockPosition(), SITES).isValid();
        if (inside ? INSIDE.add(player.getUUID()) : INSIDE.remove(player.getUUID())) {
            PacketDistributor.sendToPlayer(player, new SiteMusic(inside));
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        INSIDE.remove(event.getEntity().getUUID());
    }
}
