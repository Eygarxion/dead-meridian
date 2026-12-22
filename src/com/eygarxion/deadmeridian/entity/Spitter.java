package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.SpitterAttackGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;


public class Spitter extends DeadMeridianZombie {
    public static final byte STATE_IDLE = 0;
    public static final byte STATE_CHARGE = 1;
    public static final byte STATE_SPIT = 2;
    public static final int CHARGE_TICKS = 22;
    public static final int SPIT_TICKS = 12;
    public static final int RELEASE_TICK = 3;

    private static final EntityDataAccessor<Byte> STATE = SynchedEntityData.defineId(Spitter.class, EntityDataSerializers.BYTE);

    private int stateStart;

    public Spitter(EntityType<? extends Spitter> type, Level level) {
        super(type, level);
        xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 18.0)
                .add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.ATTACK_DAMAGE, 3.0)
                .add(Attributes.FOLLOW_RANGE, 32.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(STATE, STATE_IDLE);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new SpitterAttackGoal(this));
        goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public byte getState() {
        return entityData.get(STATE);
    }

    public void setState(byte state) {
        entityData.set(STATE, state);
        stateStart = tickCount;
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (STATE.equals(key) && level().isClientSide()) {
            stateStart = tickCount;
        }
    }

    public float swell(float partialTick) {
        if (getState() != STATE_CHARGE) {
            return 0.0F;
        }
        return Math.min(1.0F, (tickCount - stateStart + partialTick) / CHARGE_TICKS);
    }

    public float spit(float partialTick) {
        if (getState() != STATE_SPIT) {
            return 0.0F;
        }
        return Math.min(1.0F, (tickCount - stateStart + partialTick) / SPIT_TICKS);
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getState() == STATE_IDLE ? ModSounds.SPITTER_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.SPITTER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.SPITTER_DEATH.get();
    }
}
