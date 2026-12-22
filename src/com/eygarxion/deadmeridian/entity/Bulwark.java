package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.BulwarkCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;


public class Bulwark extends DeadMeridianZombie {
    public static final byte ACTION_NONE = 0;
    public static final byte ACTION_CHARGE = 1;
    public static final byte ACTION_STUN = 2;
    public static final byte ACTION_PUNCH = 3;
    public static final byte ACTION_BASH = 4;
    public static final byte ACTION_LIFT = 5;
    public static final byte ACTION_ROAR = 6;

    private static final double SHIELD_LOW = 0.95;
    private static final double SHIELD_HIGH = 3.0;
    private static final double FRONT = 0.3;
    private static final float BULLET_THROUGH = 0.25F;

    private static final EntityDataAccessor<Byte> ACTION = SynchedEntityData.defineId(Bulwark.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Boolean> GUARDING = SynchedEntityData.defineId(Bulwark.class, EntityDataSerializers.BOOLEAN);

    public final AnimationState chargeAnimation = new AnimationState();
    public final AnimationState stunAnimation = new AnimationState();
    public final AnimationState punchAnimation = new AnimationState();
    public final AnimationState bashAnimation = new AnimationState();
    public final AnimationState liftAnimation = new AnimationState();
    public final AnimationState roarAnimation = new AnimationState();

    private final ServerBossEvent bossEvent = new ServerBossEvent(Component.translatable("entity.deadmeridian.bulwark"),
            BossEvent.BossBarColor.BLUE, BossEvent.BossBarOverlay.NOTCHED_10);
    private float guard;
    private float guardO;
    private int guardTicks;
    private int shieldBroken;
    private int shots;
    private int shotsToGuard;

    public Bulwark(EntityType<? extends Bulwark> type, Level level) {
        super(type, level);
        xpReward = 70;
        shotsToGuard = 1 + random.nextInt(2);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 650.0)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 13.0)
                .add(Attributes.ATTACK_KNOCKBACK, 1.4)
                .add(Attributes.ARMOR, 24.0)
                .add(Attributes.ARMOR_TOUGHNESS, 14.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.FOLLOW_RANGE, 48.0)
                .add(Attributes.STEP_HEIGHT, 1.5);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ACTION, ACTION_NONE);
        builder.define(GUARDING, false);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new BulwarkCombatGoal(this));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public byte getAction() {
        return entityData.get(ACTION);
    }

    public void setAction(byte action) {
        entityData.set(ACTION, action);
    }

    public boolean guarding() {
        return entityData.get(GUARDING) || getAction() == ACTION_CHARGE;
    }

    public void raiseGuard(int ticks) {
        if (shieldBroken > 0 || getAction() == ACTION_STUN) {
            return;
        }
        guardTicks = Math.max(guardTicks, ticks);
        entityData.set(GUARDING, true);
    }

    public void lowerGuard() {
        guardTicks = 0;
        entityData.set(GUARDING, false);
    }

    public float guard(float partialTick) {
        return Mth.lerp(partialTick, guardO, guard);
    }

    public boolean enraged() {
        return getHealth() < getMaxHealth() * 0.5F;
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (ACTION.equals(key) && level().isClientSide()) {
            byte action = getAction();
            toggle(chargeAnimation, action == ACTION_CHARGE);
            toggle(stunAnimation, action == ACTION_STUN);
            toggle(punchAnimation, action == ACTION_PUNCH);
            toggle(bashAnimation, action == ACTION_BASH);
            toggle(liftAnimation, action == ACTION_LIFT);
            toggle(roarAnimation, action == ACTION_ROAR);
        }
    }

    private void toggle(AnimationState state, boolean running) {
        if (running) {
            state.start(tickCount);
        } else {
            state.stop();
        }
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) {
            guardO = guard;
            guard += Mth.clamp((guarding() ? 1.0F : 0.0F) - guard, -0.15F, 0.15F);
        }
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        bossEvent.setProgress(getHealth() / getMaxHealth());
        if (guardTicks > 0 && --guardTicks == 0) {
            lowerGuard();
        }
        if (shieldBroken > 0) {
            shieldBroken--;
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (level().isClientSide() || source.is(DamageTypeTags.BYPASSES_SHIELD)) {
            return super.hurt(source, amount);
        }
        Entity direct = source.getDirectEntity();
        if (direct instanceof Projectile) {
            Vec3 motion = direct.getDeltaMovement();
            Vec3 from = motion.lengthSqr() > 1.0E-4 ? motion.reverse() : direct.position().subtract(position());
            if (guarding() && inFront(from) && covers(impactHeight(direct))) {
                deflect(direct);
                amount *= BULLET_THROUGH;
            } else if (++shots >= shotsToGuard) {
                shots = 0;
                shotsToGuard = 1 + random.nextInt(2);
                raiseGuard(90 + random.nextInt(60));
            }
        } else if (direct instanceof LivingEntity attacker && direct == source.getEntity()) {
            if (guarding() && inFront(attacker.position().subtract(position()))) {
                block(attacker);
                return false;
            }
            if (getAction() == ACTION_NONE && random.nextBoolean()) {
                raiseGuard(60 + random.nextInt(40));
            }
        }
        return super.hurt(source, amount);
    }

    private boolean inFront(Vec3 toward) {
        Vec3 flat = new Vec3(toward.x, 0.0, toward.z);
        if (flat.lengthSqr() < 1.0E-6) {
            return false;
        }
        return Vec3.directionFromRotation(0.0F, yBodyRot).dot(flat.normalize()) > FRONT;
    }

    private boolean covers(double height) {
        float scale = getScale();
        return height > SHIELD_LOW * scale && height < SHIELD_HIGH * scale;
    }

    private double impactHeight(Entity projectile) {
        Vec3 at = projectile.position();
        Vec3 motion = projectile.getDeltaMovement();
        double horizontal = motion.x * motion.x + motion.z * motion.z;
        double t = horizontal < 1.0E-6 ? 0.0 : ((getX() - at.x) * motion.x + (getZ() - at.z) * motion.z) / horizontal;
        return at.y + motion.y * t - getY();
    }

    private void deflect(Entity projectile) {
        playSound(SoundEvents.SHIELD_BLOCK, 1.0F, 1.5F + random.nextFloat() * 0.3F);
        if (level() instanceof ServerLevel server) {
            Vec3 at = position().add(Vec3.directionFromRotation(0.0F, yBodyRot).scale(0.9)).add(0.0, impactHeight(projectile), 0.0);
            server.sendParticles(ParticleTypes.CRIT, at.x, at.y, at.z, 6, 0.1, 0.1, 0.1, 0.25);
        }
    }

    private void block(LivingEntity attacker) {
        playSound(SoundEvents.SHIELD_BLOCK, 1.2F, 0.8F + random.nextFloat() * 0.2F);
        attacker.knockback(0.6, getX() - attacker.getX(), getZ() - attacker.getZ());
        if (attacker.getMainHandItem().getItem() instanceof AxeItem) {
            shieldBroken = 100;
            lowerGuard();
            playSound(SoundEvents.SHIELD_BREAK, 1.2F, 0.8F);
        }
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return null;
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
        float yaw = yBodyRot * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.cos(yaw) * 0.6 - Mth.sin(yaw) * 0.2, dimensions.height() + 0.1, -Mth.sin(yaw) * 0.6 + Mth.cos(yaw) * 0.2);
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        bossEvent.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bossEvent.removePlayer(player);
    }

    @Override
    public void setCustomName(Component name) {
        super.setCustomName(name);
        if (name != null) {
            bossEvent.setName(name);
        }
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit) {
            playSound(ModSounds.ABOMINATION_ATTACK.get(), 1.5F, 1.1F);
        }
        return hit;
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ModSounds.BULWARK_STEP.get(), 0.8F, 1.0F);
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.BULWARK_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.BULWARK_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.BULWARK_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
