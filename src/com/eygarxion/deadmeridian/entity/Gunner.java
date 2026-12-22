package com.eygarxion.deadmeridian.entity;

import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;


public interface Gunner {
    byte RECOIL_EVENT = 90;

    boolean armed();

    void setAiming(boolean value);

    void setKneeling(boolean value);

    void setSitting(boolean value);

    void setTalking(boolean value);

    default void burstEnded() {
    }

    default boolean holdFire() {
        return false;
    }

    default float spread() {
        return 1.0F;
    }

    default int burstPause() {
        return 90;
    }

    default int burstSize(RandomSource random) {
        int[] sizes = {1, 2, 2, 3};
        return sizes[random.nextInt(sizes.length)];
    }

    default double engageRange() {
        return 26.0;
    }

    default boolean mayChase(LivingEntity target) {
        return true;
    }

    default boolean ally(Entity other) {
        return false;
    }
}
