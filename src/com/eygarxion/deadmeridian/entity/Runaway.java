package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.RunawayCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;


public class Runaway extends StoryBoss {
    public static final byte ACTION_CROUCH = 1;
    public static final byte ACTION_LEAP = 2;
    public static final byte ACTION_SCREECH = 3;
    public static final byte ACTION_PIN = 4;
    public static final int CROUCH_TICKS = 9;
    public static final int SCREECH_TICKS = 36;
    public static final int PIN_TICKS = 34;
    private float climb;
    private float climbO;
    private static final EntityDataAccessor<Boolean> CLIMBING = SynchedEntityData.defineId(Runaway.class, EntityDataSerializers.BOOLEAN);

    public Runaway(EntityType<? extends Runaway> type, Level level) {
        super(type, level, "runaway", BossEvent.BossBarColor.YELLOW);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 380.0)
                .add(Attributes.MOVEMENT_SPEED, 0.36)
                .add(Attributes.ATTACK_DAMAGE, 10.0)
                .add(Attributes.ARMOR, 12.0)
                .add(Attributes.ARMOR_TOUGHNESS, 6.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                .add(Attributes.FOLLOW_RANGE, 56.0)
                .add(Attributes.STEP_HEIGHT, 1.5)
                .add(Attributes.SAFE_FALL_DISTANCE, 60.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(CLIMBING, false);
    }

    @Override
    protected PathNavigation createNavigation(Level level) {
        return new WallClimberNavigation(this, level);
    }

    @Override
    protected Goal combatGoal() {
        return new RunawayCombatGoal(this);
    }

    @Override
    protected int actionLength(byte action) {
        return switch (action) {
            case ACTION_CROUCH -> CROUCH_TICKS;
            case ACTION_SCREECH -> SCREECH_TICKS;
            case ACTION_PIN -> PIN_TICKS;
            default -> 20;
        };
    }

    public boolean climbing() {
        return entityData.get(CLIMBING);
    }

    public float climb(float partialTick) {
        return Mth.lerp(partialTick, climbO, climb);
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) {
            climbO = climb;
            climb = Mth.clamp(climb + (climbing() && !onGround() ? 0.25F : -0.2F), 0.0F, 1.0F);
        } else {
            boolean climb = horizontalCollision && getAction() == ACTION_NONE;
            if (climb != climbing()) {
                entityData.set(CLIMBING, climb);
            }
            if (climb && tickCount % 8 == 0) {
                playSound(ModSounds.RUNAWAY_CLIMB.get(), 0.9F, 0.9F + random.nextFloat() * 0.2F);
            }
        }
    }

    @Override
    public boolean onClimbable() {
        return climbing();
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit) {
            playSound(ModSounds.RUNAWAY_ATTACK.get(), 1.4F, 0.9F + random.nextFloat() * 0.2F);
        }
        return hit;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getAction() == ACTION_NONE ? ModSounds.RUNAWAY_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.RUNAWAY_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.RUNAWAY_DEATH.get();
    }
}
