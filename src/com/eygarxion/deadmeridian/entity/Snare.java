package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.SnareGoal;
import com.eygarxion.deadmeridian.entity.projectile.SnareGlob;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;


public class Snare extends DeadMeridianZombie {
    public static final byte STATE_IDLE = 0;
    public static final byte STATE_AIM = 1;
    public static final byte STATE_PULL = 2;
    public static final int AIM_TICKS = 18;
    public static final int PULL_TICKS = 34;
    private static final int RETRACT_TICKS = 6;

    private static final EntityDataAccessor<Byte> STATE = SynchedEntityData.defineId(Snare.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Integer> TETHER = SynchedEntityData.defineId(Snare.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> CLIMBING = SynchedEntityData.defineId(Snare.class, EntityDataSerializers.BOOLEAN);

    private int stateStart;
    private int pullTicks;
    private byte seenState;
    private int globSearch;
    private SnareGlob glob;
    private Vec3 tongueEnd;
    private int retract;
    private float climbAmount;
    private float climbAmountO;
    public Vec3 cinematicTongue;
    public float cinematicReach;

    public Snare(EntityType<? extends Snare> type, Level level) {
        super(type, level);
        xpReward = 10;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 22.0)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.ATTACK_DAMAGE, 0.0)
                .add(Attributes.FOLLOW_RANGE, 36.0)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .add(Attributes.SAFE_FALL_DISTANCE, 8.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(STATE, STATE_IDLE);
        builder.define(TETHER, -1);
        builder.define(CLIMBING, false);
    }

    @Override
    protected PathNavigation createNavigation(Level level) {
        return new WallClimberNavigation(this, level);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new SnareGoal(this));
        goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8));
        goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 16.0F));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) {
            entityData.set(CLIMBING, horizontalCollision && getState() == STATE_IDLE);
            tickTether();
        } else {
            tickTongue();
        }
    }

    private void tickTongue() {
        climbAmountO = climbAmount;
        climbAmount = climbing() ? Math.min(1.0F, climbAmount + 0.25F) : Math.max(0.0F, climbAmount - 0.15F);
        byte state = getState();
        if (seenState == STATE_AIM && state != STATE_AIM) {
            globSearch = 4;
        }
        seenState = state;
        if (glob == null && globSearch > 0) {
            globSearch--;
            for (SnareGlob candidate : level().getEntitiesOfClass(SnareGlob.class, getBoundingBox().inflate(6.0))) {
                if (candidate.getOwner() == this) {
                    glob = candidate;
                    globSearch = 0;
                    break;
                }
            }
        }
        if (glob != null && glob.isRemoved()) {
            glob = null;
        }
        LivingEntity caught = tethered();
        if (caught != null) {
            glob = null;
            tongueEnd = caught.position().add(0.0, caught.getBbHeight() * 0.6, 0.0);
            retract = RETRACT_TICKS;
        } else if (glob != null) {
            tongueEnd = glob.position();
            retract = RETRACT_TICKS;
        } else if (retract > 0) {
            retract--;
        }
    }

    public float climb(float partialTick) {
        return climbAmountO + (climbAmount - climbAmountO) * partialTick;
    }

    public float tongueOut(float partialTick) {
        if (cinematicReach > 0.0F && cinematicTongue != null) {
            return cinematicReach;
        }
        if (tethered() != null || glob != null) {
            return 1.0F;
        }
        return retract <= 0 ? 0.0F : Math.max(0.0F, (retract - partialTick) / RETRACT_TICKS);
    }

    public Vec3 tongueEnd(float partialTick) {
        if (cinematicReach > 0.0F && cinematicTongue != null) {
            return cinematicTongue;
        }
        LivingEntity caught = tethered();
        if (caught != null) {
            return caught.getPosition(partialTick).add(0.0, caught.getBbHeight() * 0.6, 0.0);
        }
        if (glob != null) {
            return glob.getPosition(partialTick);
        }
        return tongueEnd;
    }

    private void tickTether() {
        LivingEntity caught = tethered();
        if (getState() != STATE_PULL) {
            return;
        }
        if (caught == null || !caught.isAlive() || !isAlive() || ++pullTicks > PULL_TICKS || caught.distanceToSqr(this) < 4.0
                || caught.distanceToSqr(this) > 30.0 * 30.0 || caught instanceof Player player && (player.isCreative() || player.isSpectator())) {
            release(caught);
            return;
        }
        Vec3 toward = getEyePosition().subtract(caught.position()).normalize();
        double strength = 0.34;
        Vec3 motion = caught.getDeltaMovement().scale(0.4).add(toward.x * strength, Math.max(0.05, toward.y * strength) + 0.04, toward.z * strength);
        caught.setDeltaMovement(motion);
        caught.hurtMarked = true;
        caught.fallDistance = 0.0F;
        caught.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 20, 3, false, false, true));
        if (pullTicks % 8 == 0) {
            playSound(ModSounds.SNARE_PULL.get(), 0.8F, 0.9F + random.nextFloat() * 0.2F);
        }
    }

    public void catchTarget(LivingEntity target) {
        if (getState() == STATE_PULL || !isAlive()) {
            return;
        }
        entityData.set(TETHER, target.getId());
        pullTicks = 0;
        setState(STATE_PULL);
    }

    private void release(LivingEntity caught) {
        if (caught != null && caught.isAlive()) {
            caught.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 70, 2));
        }
        entityData.set(TETHER, -1);
        setState(STATE_IDLE);
    }

    public LivingEntity tethered() {
        int id = entityData.get(TETHER);
        return id >= 0 && level().getEntity(id) instanceof LivingEntity living ? living : null;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean hurt = super.hurt(source, amount);
        if (hurt && getState() == STATE_PULL && !level().isClientSide && (amount >= 3.0F || random.nextFloat() < 0.5F)) {
            release(tethered());
        }
        return hurt;
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!level().isClientSide && getState() == STATE_PULL) {
            release(tethered());
        }
        super.remove(reason);
    }

    @Override
    public boolean onClimbable() {
        return entityData.get(CLIMBING);
    }

    public boolean climbing() {
        return entityData.get(CLIMBING);
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        return false;
    }

    @Override
    protected void checkFallDamage(double y, boolean onGround, BlockState state, BlockPos pos) {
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

    public float aim(float partialTick) {
        return getState() == STATE_AIM ? Math.min(1.0F, (tickCount - stateStart + partialTick) / AIM_TICKS) : 0.0F;
    }

    public float pull(float partialTick) {
        return getState() == STATE_PULL ? Math.min(1.0F, (tickCount - stateStart + partialTick) / 4.0F) : 0.0F;
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getState() == STATE_IDLE ? ModSounds.SNARE_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.SNARE_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.SNARE_DEATH.get();
    }
}
