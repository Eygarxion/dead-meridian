package com.eygarxion.deadmeridian.story;

import com.eygarxion.deadmeridian.compat.FtbTeams;
import com.eygarxion.deadmeridian.world.GameProfile;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.fml.ModList;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;


public final class StoryTeams {
    private static final boolean FTB = ModList.get().isLoaded("ftbteams");

    private StoryTeams() {
    }

    public static UUID group(ServerPlayer player) {
        if (FTB && GameProfile.on(GameProfile.FTB_TEAMS)) {
            UUID party = FtbTeams.party(player);
            if (party != null) {
                return party;
            }
        }
        return player.getUUID();
    }

    public static Set<UUID> members(ServerPlayer player) {
        Set<UUID> members = new HashSet<>();
        if (FTB && GameProfile.on(GameProfile.FTB_TEAMS)) {
            members.addAll(FtbTeams.members(player));
        }
        members.add(player.getUUID());
        return members;
    }

    public static List<ServerPlayer> online(ServerPlayer player) {
        UUID group = group(player);
        List<ServerPlayer> online = new ArrayList<>();
        for (ServerPlayer other : player.server.getPlayerList().getPlayers()) {
            if (other == player || group(other).equals(group)) {
                online.add(other);
            }
        }
        return online;
    }
}
