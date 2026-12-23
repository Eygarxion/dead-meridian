package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.BroodMotherCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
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
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;


public class BroodMother extends StoryBoss {
    public static final byte ACTION_BIRTH = 1;
    public static final byte ACTION_SPIT = 2;
    public static final byte ACTION_SLAM = 3;
    public static final int BIRTH_TICKS = 30;
    public static final int SPIT_TICKS = 16;
    public static final int SLAM_TICKS = 14;

    private int burstStage;

    public BroodMother(EntityType<? extends BroodMother> type, Level level) {
        super(type, level, "brood_mother", BossEvent.BossBarColor.PINK);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 460.0)
                .add(Attributes.MOVEMENT_SPEED, 0.2)
                .add(Attributes.ATTACK_DAMAGE, 13.0)
                .add(Attributes.ARMOR, 16.0)
                .add(Attributes.ARMOR_TOUGHNESS, 8.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.95)
                .add(Attributes.FOLLOW_RANGE, 40.0)
                .add(Attributes.STEP_HEIGHT, 1.0);
    }

    @Override
    protected Goal combatGoal() {
        return new BroodMotherCombatGoal(this);
    }

    @Override
    protected int actionLength(byte action) {
        return switch (action) {
            case ACTION_BIRTH -> BIRTH_TICKS;
            case ACTION_SPIT -> SPIT_TICKS;
            case ACTION_SLAM -> SLAM_TICKS;
            default -> 20;
        };
    }

    public int burstStage() {
        return burstStage;
    }

    public boolean nextBurst() {
        int due = (int) ((1.0F - getHealth() / getMaxHealth()) * 4.0F);
        if (due > burstStage) {
            burstStage = due;
            return true;
        }
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("BurstStage", burstStage);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        burstStage = tag.getInt("BurstStage");
    }

    @Override
    public AABB getBoundingBoxForCulling() {
        return super.getBoundingBoxForCulling().inflate(2.5);
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ModSounds.BROOD_MOTHER_STEP.get(), 0.8F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getAction() == ACTION_NONE ? ModSounds.BROOD_MOTHER_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.BROOD_MOTHER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.BROOD_MOTHER_DEATH.get();
    }
}
