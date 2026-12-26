package com.eygarxion.deadmeridian.entity;

import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;

public abstract class StoryBoss extends Boss {
    protected StoryBoss(EntityType<? extends Zombie> type, Level level, String name, BossEvent.BossBarColor color) {
        super(type, level, name, color, 80);
        setPersistenceRequired();
    }

    @Override
    public int corpseTicks() {
        return 48;
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected float getSoundVolume() {
        return 1.8F;
    }
}
