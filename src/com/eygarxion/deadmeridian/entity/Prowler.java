package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.ProwlerHuntGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;


public class Prowler extends DeadMeridianZombie {
    public static final byte PHASE_IDLE = 0;
    public static final byte PHASE_STALK = 1;
    public static final byte PHASE_CROUCH = 2;
    public static final byte PHASE_LEAP = 3;
    public static final byte PHASE_RECOVER = 4;

    private static final EntityDataAccessor<Byte> PHASE = SynchedEntityData.defineId(Prowler.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Boolean> CLIMBING = SynchedEntityData.defineId(Prowler.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> WATCHED = SynchedEntityData.defineId(Prowler.class, EntityDataSerializers.BOOLEAN);

    public final AnimationState crouchAnimation = new AnimationState();
    public final AnimationState leapAnimation = new AnimationState();
    public final AnimationState shyAnimation = new AnimationState();
    public final AnimationState landAnimation = new AnimationState();
    private static final EntityDimensions LOW = EntityDimensions.scalable(0.7F, 1.35F).withEyeHeight(1.15F);
    private boolean scaling;
    private float climbAmount;
    private float climbAmountO;

    public Prowler(EntityType<? extends Prowler> type, Level level) {
        super(type, level);
        xpReward = 10;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 30.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.ATTACK_DAMAGE, 3.0)
                .add(Attributes.FOLLOW_RANGE, 40.0)
                .add(Attributes.SAFE_FALL_DISTANCE, 6.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PHASE, PHASE_IDLE);
        builder.define(CLIMBING, false);
        builder.define(WATCHED, false);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new ProwlerHuntGoal(this));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 1.0));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    protected PathNavigation createNavigation(Level level) {
        return new WallClimberNavigation(this, level);
    }

    @Override
    public void tick() {
        noPhysics = scaling;
        super.tick();
        if (level().isClientSide()) {
            climbAmountO = climbAmount;
            climbAmount = isClimbing() ? Math.min(1.0F, climbAmount + 0.25F) : Math.max(0.0F, climbAmount - 0.15F);
        } else {
            if (!scaling && isNoGravity()) {
                setNoGravity(false);
            }
            entityData.set(CLIMBING, scaling || horizontalCollision && getPhase() != PHASE_LEAP);
        }
    }

    public void setScaling(boolean scaling) {
        this.scaling = scaling;
        noPhysics = scaling;
        setNoGravity(scaling);
        if (scaling) {
            entityData.set(CLIMBING, true);
        }
    }

    public boolean isScaling() {
        return scaling;
    }

    public boolean isWatched() {
        return entityData.get(WATCHED);
    }

    public void setWatched(boolean watched) {
        if (watched != isWatched()) {
            entityData.set(WATCHED, watched);
        }
    }

    @Override
    public boolean onClimbable() {
        return isClimbing() && getPhase() != PHASE_LEAP;
    }

    public boolean isClimbing() {
        return entityData.get(CLIMBING);
    }

    public float climb(float partialTick) {
        return climbAmountO + (climbAmount - climbAmountO) * partialTick;
    }

    @Override
    public EntityDimensions getDefaultDimensions(Pose pose) {
        byte phase = entityData == null ? PHASE_IDLE : getPhase();
        return phase == PHASE_CROUCH || phase == PHASE_LEAP ? LOW : super.getDefaultDimensions(pose);
    }

    public byte getPhase() {
        return entityData.get(PHASE);
    }

    public void setPhase(byte phase) {
        entityData.set(PHASE, phase);
        if (phase == PHASE_LEAP) {
            entityData.set(CLIMBING, false);
        }
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (PHASE.equals(key)) {
            refreshDimensions();
        }
        if (PHASE.equals(key) && level().isClientSide()) {
            byte phase = getPhase();
            if (phase == PHASE_RECOVER) {
                landAnimation.start(tickCount);
            } else {
                landAnimation.stop();
            }
            if (phase == PHASE_CROUCH) {
                crouchAnimation.start(tickCount);
            } else {
                crouchAnimation.stop();
            }
            if (phase == PHASE_LEAP) {
                leapAnimation.start(tickCount);
            } else {
                leapAnimation.stop();
            }
        }
        if (WATCHED.equals(key) && level().isClientSide()) {
            if (isWatched()) {
                shyAnimation.start(tickCount);
            } else {
                shyAnimation.stop();
            }
        }
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        return false;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getPhase() == PHASE_CROUCH ? null : ModSounds.PROWLER_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.PROWLER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.PROWLER_DEATH.get();
    }
}
