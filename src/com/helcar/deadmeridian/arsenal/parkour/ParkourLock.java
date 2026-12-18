package com.helcar.deadmeridian.arsenal.parkour;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import java.util.function.Predicate;


public final class ParkourLock {
    private static Predicate<Player> client = player -> false;

    private ParkourLock() {
    }

    public static void client(Predicate<Player> check) {
        client = check;
    }

    public static boolean locked(LivingEntity entity) {
        if (!(entity instanceof Player player)) {
            return false;
        }
        return player.level().isClientSide() ? client.test(player) : ParkourServer.locked(player);
    }
}
