package com.eygarxion.deadmeridian.compat;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;


public final class Downed {
    private static boolean enabled;

    private Downed() {
    }

    static void enable() {
        enabled = true;
    }

    public static boolean is(Entity entity) {
        return enabled && entity instanceof Player player && ReviveCompat.bleeding(player);
    }
}
