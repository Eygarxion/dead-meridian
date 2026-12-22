package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import com.eygarxion.deadmeridian.world.Noise;
import com.eygarxion.deadmeridian.world.Stealth;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AnimationState;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import java.util.Map;
import java.util.WeakHashMap;


public class BlindZombie extends DeadMeridianZombie implements Noise.Listener {
    private static final double SPRINT_RANGE = 36.0;
    private static final double WALK_RANGE = 22.0;
    private static final double JUMP_RANGE = 26.0;
    private static final double SNEAK_RANGE = 2.5;
    private static final int MEMORY_TICKS = 60;

    private static final EntityDataAccessor<Boolean> LISTENING = SynchedEntityData.defineId(BlindZombie.class, EntityDataSerializers.BOOLEAN);

    public final AnimationState listenAnimation = new AnimationState();
    private final Map<Player, Vec3> lastPositions = new WeakHashMap<>();
    private Vec3 lastHeard;
    private int lastHeardTick = -1000;
    private int listenTicks;
    private static final int ALERT_COOLDOWN = 160;
    private int alertReady;

    public BlindZombie(EntityType<? extends BlindZombie> type, Level level) {
        super(type, level);
        xpReward = 9;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 30.0)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ATTACK_DAMAGE, 6.0)
                .add(Attributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(LISTENING, false);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.3, false));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.7));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
    }

    @Override
    public double hearingMultiplier() {
        return 1.5;
    }

    @Override
    public void hear(Vec3 pos, LivingEntity source, double loudness) {
        if (source instanceof Player player && !player.isCreative() && !player.isSpectator()) {
            acquire(player);
        } else {
            heardSomething(pos);
        }
    }

    private void heardSomething(Vec3 pos) {
        lastHeard = pos;
        lastHeardTick = tickCount;
        startListening();
    }

    private void acquire(Player player) {
        boolean fresh = getTarget() == null;
        setTarget(player);
        heardSomething(player.position());
        if (fresh && tickCount >= alertReady) {
            playSound(ModSounds.BLIND_ALERT.get(), 2.0F, 1.0F);
            alertReady = tickCount + ALERT_COOLDOWN;
        }
    }

    private void startListening() {
        if (listenTicks <= 0) {
            entityData.set(LISTENING, true);
        }
        listenTicks = 24;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (listenTicks > 0 && --listenTicks == 0) {
            entityData.set(LISTENING, false);
        }
        if (tickCount % 5 == 0) {
            listen();
        }
        LivingEntity target = getTarget();
        if (target != null && tickCount - lastHeardTick > MEMORY_TICKS && distanceToSqr(target) > 4.0) {
            setTarget(null);
            if (lastHeard != null) {
                getNavigation().moveTo(lastHeard.x, lastHeard.y, lastHeard.z, 1.0);
            }
        }
    }

    private void listen() {
        for (Player player : level().players()) {
            if (player.isCreative() || player.isSpectator() || !player.isAlive() || distanceToSqr(player) > SPRINT_RANGE * SPRINT_RANGE) {
                lastPositions.remove(player);
                continue;
            }
            double range = loudness(player) * SkillEffects.value(player, ModAttributes.STEP_NOISE);
            if (range > 0.0 && distanceToSqr(player) < range * range) {
                acquire(player);
            }
        }
    }

    private double loudness(Player player) {
        Vec3 now = player.position();
        Vec3 before = lastPositions.put(player, now);
        if (before == null) {
            return 0.0;
        }
        Vec3 moved = now.subtract(before);
        double flat = moved.x * moved.x + moved.z * moved.z;
        if (flat < 0.01 && Math.abs(moved.y) < 0.2) {
            return 0.0;
        }
        if (Stealth.low(player)) {
            return SNEAK_RANGE;
        }
        if (player.isSprinting()) {
            return SPRINT_RANGE;
        }
        if (!player.onGround() && moved.y > 0.3) {
            return JUMP_RANGE;
        }
        return WALK_RANGE;
    }

    public boolean isListening() {
        return entityData.get(LISTENING);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (LISTENING.equals(key) && level().isClientSide()) {
            if (isListening()) {
                listenAnimation.start(tickCount);
            } else {
                listenAnimation.stop();
            }
        }
    }

    @Override
    public int getAmbientSoundInterval() {
        return 100;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.BLIND_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.BLIND_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.BLIND_DEATH.get();
    }
}
