package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.ScreamerAlarmGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;


public class Screamer extends DeadMeridianZombie {
    public static final byte STATE_IDLE = 0;
    public static final byte STATE_ALERT = 1;
    public static final byte STATE_SCREAM = 2;

    private static final EntityDataAccessor<Byte> STATE = SynchedEntityData.defineId(Screamer.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Byte> CRIES = SynchedEntityData.defineId(Screamer.class, EntityDataSerializers.BYTE);

    public final AnimationState alertAnimation = new AnimationState();
    public final AnimationState screamAnimation = new AnimationState();
    private ScreamerAlarmGoal alarm;
    private float alertAmount;
    private float alertAmountO;
    private float screamAmount;
    private float screamAmountO;

    public Screamer(EntityType<? extends Screamer> type, Level level) {
        super(type, level);
        xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 10.0)
                .add(Attributes.MOVEMENT_SPEED, 0.2)
                .add(Attributes.ATTACK_DAMAGE, 0.0)
                .add(Attributes.FOLLOW_RANGE, 24.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(STATE, STATE_IDLE);
        builder.define(CRIES, (byte) 0);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) {
            byte state = getState();
            alertAmountO = alertAmount;
            screamAmountO = screamAmount;
            alertAmount = approach(alertAmount, state == STATE_ALERT ? 1.0F : 0.0F, 0.2F, 0.12F);
            screamAmount = approach(screamAmount, state == STATE_SCREAM ? 1.0F : 0.0F, 0.25F, 0.07F);
        }
    }

    private static float approach(float value, float goal, float up, float down) {
        return value < goal ? Math.min(goal, value + up) : Math.max(goal, value - down);
    }

    public float alert(float partialTick) {
        return alertAmountO + (alertAmount - alertAmountO) * partialTick;
    }

    public float scream(float partialTick) {
        return screamAmountO + (screamAmount - screamAmountO) * partialTick;
    }

    public void cry() {
        entityData.set(CRIES, (byte) (entityData.get(CRIES) + 1));
    }

    @Override
    protected void addBehaviourGoals() {
        alarm = new ScreamerAlarmGoal(this);
        goalSelector.addGoal(1, alarm);
        goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
    }

    public byte getState() {
        return entityData.get(STATE);
    }

    private boolean screamed;

    public void setState(byte state) {
        entityData.set(STATE, state);
        if (state == STATE_SCREAM) {
            screamed = true;
        }
    }

    public boolean screamed() {
        return screamed;
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (!level().isClientSide()) {
            return;
        }
        if (STATE.equals(key)) {
            if (getState() == STATE_ALERT) {
                alertAnimation.start(tickCount);
            } else {
                alertAnimation.stop();
            }
        } else if (CRIES.equals(key)) {
            screamAnimation.start(tickCount);
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean hurt = super.hurt(source, amount);
        if (hurt && isAlive() && alarm != null && (source.getEntity() instanceof Player || source.getEntity() instanceof Bandit)) {
            alarm.provoke((LivingEntity) source.getEntity());
        }
        return hurt;
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        return false;
    }

    @Override
    public boolean isPushable() {
        return getState() == STATE_IDLE && super.isPushable();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getState() == STATE_IDLE ? ModSounds.SCREAMER_SOB.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.SCREAMER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return null;
    }

    @Override
    public float getVoicePitch() {
        return 1.0F + (random.nextFloat() - 0.5F) * 0.1F;
    }
}
