package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.SubjectZeroCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;


public class SubjectZero extends StoryBoss {
    public static final byte ACTION_PULSE = 1;
    public static final byte ACTION_BLINK = 2;
    public static final byte ACTION_LAUGH = 3;
    public static final int PULSE_TICKS = 30;
    public static final int BLINK_TICKS = 10;
    public static final int LAUGH_TICKS = 40;

    private int hordeStage;

    public SubjectZero(EntityType<? extends SubjectZero> type, Level level) {
        super(type, level, "subject_zero", BossEvent.BossBarColor.BLUE);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 520.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.ATTACK_DAMAGE, 14.0)
                .add(Attributes.ARMOR, 18.0)
                .add(Attributes.ARMOR_TOUGHNESS, 8.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.8)
                .add(Attributes.FOLLOW_RANGE, 64.0)
                .add(Attributes.STEP_HEIGHT, 1.0);
    }

    @Override
    protected Goal combatGoal() {
        return new SubjectZeroCombatGoal(this);
    }

    @Override
    protected int actionLength(byte action) {
        return switch (action) {
            case ACTION_PULSE -> PULSE_TICKS;
            case ACTION_BLINK -> BLINK_TICKS;
            case ACTION_LAUGH -> LAUGH_TICKS;
            default -> 20;
        };
    }

    public boolean nextHorde() {
        float frac = getHealth() / getMaxHealth();
        int due = frac < 0.25F ? 2 : frac < 0.5F ? 1 : 0;
        if (due > hordeStage) {
            hordeStage = due;
            return true;
        }
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("HordeStage", hordeStage);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        hordeStage = tag.getInt("HordeStage");
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getAction() == ACTION_NONE ? ModSounds.SUBJECT_ZERO_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.SUBJECT_ZERO_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.SUBJECT_ZERO_DEATH.get();
    }
}
