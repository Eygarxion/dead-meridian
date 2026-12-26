package com.eygarxion.deadmeridian.compat;

import dev.ftb.mods.ftbteams.api.FTBTeamsAPI;
import dev.ftb.mods.ftbteams.api.Team;
import net.minecraft.server.level.ServerPlayer;

import java.util.Optional;
import java.util.Set;
import java.util.UUID;

public final class FtbTeams {
    private FtbTeams() {
    }

    private static Optional<Team> team(ServerPlayer player) {
        if (!FTBTeamsAPI.api().isManagerLoaded()) {
            return Optional.empty();
        }
        return FTBTeamsAPI.api().getManager().getTeamForPlayer(player).filter(Team::isPartyTeam);
    }

    public static UUID party(ServerPlayer player) {
        return team(player).map(Team::getTeamId).orElse(null);
    }

    public static Set<UUID> members(ServerPlayer player) {
        return team(player).map(Team::getMembers).orElse(Set.of());
    }
}
