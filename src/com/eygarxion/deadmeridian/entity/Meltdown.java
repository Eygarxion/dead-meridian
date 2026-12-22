package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.MeltdownCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.world.RadiationEvents;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import org.joml.Vector3f;


public class Meltdown extends DeadMeridianZombie {
    public static final byte ACTION_NONE = 0;
    public static final byte ACTION_LOB = 1;
    public static final byte ACTION_VENT = 2;
    public static final int LOB_TICKS = 24;
    public static final int VENT_TICKS = 34;
    public static final DustParticleOptions GLOW = new DustParticleOptions(new Vector3f(0.55F, 1.0F, 0.3F), 1.4F);

    private static final EntityDataAccessor<Byte> ACTION = SynchedEntityData.defineId(Meltdown.class, EntityDataSerializers.BYTE);

    private final ServerBossEvent bossEvent = new ServerBossEvent(Component.translatable("entity.deadmeridian.meltdown"),
            BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.NOTCHED_10);
    private int actionStart;

    public Meltdown(EntityType<? extends Meltdown> type, Level level) {
        super(type, level);
        xpReward = 70;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 520.0)
                .add(Attributes.MOVEMENT_SPEED, 0.23)
                .add(Attributes.ATTACK_DAMAGE, 12.0)
                .add(Attributes.ATTACK_KNOCKBACK, 1.2)
                .add(Attributes.ARMOR, 20.0)
                .add(Attributes.ARMOR_TOUGHNESS, 10.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.FOLLOW_RANGE, 48.0)
                .add(Attributes.STEP_HEIGHT, 1.5);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ACTION, ACTION_NONE);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new MeltdownCombatGoal(this));
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public byte getAction() {
        return entityData.get(ACTION);
    }

    public void setAction(byte action) {
        entityData.set(ACTION, action);
        actionStart = tickCount;
    }

    public float actionProgress(float partialTick) {
        int length = getAction() == ACTION_VENT ? VENT_TICKS : LOB_TICKS;
        return Math.min(1.0F, (tickCount - actionStart + partialTick) / length);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (ACTION.equals(key) && level().isClientSide()) {
            actionStart = tickCount;
        }
    }

    public boolean enraged() {
        return getHealth() < getMaxHealth() * 0.5F;
    }

    public double auraRange() {
        return enraged() ? 9.0 : 7.0;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (level().isClientSide && random.nextInt(3) == 0) {
            level().addParticle(GLOW, getRandomX(0.8), getY() + random.nextDouble() * getBbHeight(), getRandomZ(0.8), 0.0, 0.02, 0.0);
        }
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        bossEvent.setProgress(getHealth() / getMaxHealth());
        if (tickCount % 20 == 0 && level() instanceof ServerLevel server) {
            double range = auraRange();
            for (ServerPlayer player : server.getPlayers(p -> p.distanceToSqr(this) < range * range)) {
                RadiationEvents.irradiate(player, 2);
            }
            server.sendParticles(GLOW, getX(), getY() + 1.0, getZ(), 12, range * 0.4, 0.4, range * 0.4, 0.0);
        }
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
            playSound(ModSounds.MELTDOWN_ATTACK.get(), 1.6F, 0.9F);
            if (target instanceof ServerPlayer player) {
                RadiationEvents.irradiate(player, 8);
            }
        }
        return hit;
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.MELTDOWN_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.MELTDOWN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.MELTDOWN_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
