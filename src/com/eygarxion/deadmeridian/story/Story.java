package com.eygarxion.deadmeridian.story;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;

import java.util.List;

public final class Story {
    public static final List<String> BOSSES = List.of("meltdown", "bulwark", "abomination", "drifter", "runaway", "brood_mother", "subject_zero");
    public static final int MET = 1 << 7;
    public static final int CURED = 1 << 8;
    public static final int IMMUNE = 1 << 9;
    public static final int OPENED = 1 << 10;
    public static final int OWED = 1 << 11;
    public static final int ALL_DNA = (1 << 7) - 1;

    private Story() {
    }

    public static int get(Player player) {
        return player.getData(ModAttachments.STORY);
    }

    public static void set(Player player, int value) {
        player.setData(ModAttachments.STORY, value);
    }

    public static boolean has(Player player, int flag) {
        return (get(player) & flag) != 0;
    }

    public static void add(Player player, int flag) {
        set(player, get(player) | flag);
    }

    public static int delivered(Player player) {
        return Integer.bitCount(get(player) & ALL_DNA);
    }

    public static void award(ServerPlayer player, String path) {
        AdvancementHolder holder = player.server.getAdvancements().get(DeadMeridian.id("story/" + path));
        if (holder == null) {
            return;
        }
        var progress = player.getAdvancements().getOrStartProgress(holder);
        for (String criterion : progress.getRemainingCriteria()) {
            player.getAdvancements().award(holder, criterion);
        }
    }
}
