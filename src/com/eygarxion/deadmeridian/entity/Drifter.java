package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.DrifterCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;

public class Drifter extends Boss {
    public static final byte ACTION_DASH = 1;
    public static final byte ACTION_CROUCH = 2;
    public static final byte ACTION_LEAP = 3;
    public static final byte ACTION_CLING = 4;
    public static final byte ACTION_SCREAM = 5;
    public static final byte ACTION_FLURRY = 6;
    public static final int FLURRY_TICKS = 40;
    public static final int CROUCH_TICKS = 10;
    public static final int SCREAM_TICKS = 34;

    public Drifter(EntityType<? extends Drifter> type, Level level) {
        super(type, level, "drifter", BossEvent.BossBarColor.PURPLE, 60);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 420.0)
                .add(Attributes.MOVEMENT_SPEED, 0.33)
                .add(Attributes.ATTACK_DAMAGE, 9.0)
                .add(Attributes.ATTACK_KNOCKBACK, 0.6)
                .add(Attributes.ARMOR, 14.0)
                .add(Attributes.ARMOR_TOUGHNESS, 6.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                .add(Attributes.FOLLOW_RANGE, 48.0)
                .add(Attributes.STEP_HEIGHT, 1.5)
                .add(Attributes.SAFE_FALL_DISTANCE, 40.0);
    }

    @Override
    protected Goal combatGoal() {
        return new DrifterCombatGoal(this);
    }

    @Override
    public int corpseTicks() {
        return 46;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (isNoGravity() && getAction() != ACTION_CLING) {
            setNoGravity(false);
        }
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit) {
            playSound(ModSounds.DRIFTER_ATTACK.get(), 1.4F, 0.9F + random.nextFloat() * 0.2F);
        }
        return hit;
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getAction() == ACTION_NONE ? ModSounds.DRIFTER_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.DRIFTER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.DRIFTER_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 1.8F;
    }
}
