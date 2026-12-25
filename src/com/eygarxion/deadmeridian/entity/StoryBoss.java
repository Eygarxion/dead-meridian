package com.eygarxion.deadmeridian.entity;

import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;


public abstract class StoryBoss extends DeadMeridianZombie {
    public static final byte ACTION_NONE = 0;
    private static final EntityDataAccessor<Byte> ACTION = SynchedEntityData.defineId(StoryBoss.class, EntityDataSerializers.BYTE);

    private final ServerBossEvent bossEvent;

    protected StoryBoss(EntityType<? extends Zombie> type, Level level, String name, BossEvent.BossBarColor color) {
        super(type, level);
        bossEvent = new ServerBossEvent(Component.translatable("entity.deadmeridian." + name), color, BossEvent.BossBarOverlay.NOTCHED_10);
        xpReward = 80;
        setPersistenceRequired();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ACTION, ACTION_NONE);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, combatGoal());
        goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        targetSelector.addGoal(1, new HurtByTargetGoal(this));
        targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    protected abstract Goal combatGoal();

    public byte getAction() {
        return entityData.get(ACTION);
    }

    public void setAction(byte action) {
        entityData.set(ACTION, action);
    }

    @Override
    protected boolean focused() {
        return getAction() != ACTION_NONE;
    }

    @Override
    public int corpseTicks() {
        return 48;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        bossEvent.setProgress(0.0F);
    }

    public boolean enraged() {
        return getHealth() < getMaxHealth() * 0.5F;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        bossEvent.setProgress(getHealth() / getMaxHealth());
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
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
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected float getSoundVolume() {
        return 1.8F;
    }
}
