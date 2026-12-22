package com.eygarxion.deadmeridian.entity;

import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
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
    private int actionStart;
    private final float[] blend = new float[8];
    private final float[] blendO = new float[8];
    private int strikeTicks;
    private boolean strikeRight;
    private float lift;
    private float liftO;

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

    protected abstract int actionLength(byte action);

    public byte getAction() {
        return entityData.get(ACTION);
    }

    public void setAction(byte action) {
        entityData.set(ACTION, action);
        actionStart = tickCount;
    }

    public int actionTicks() {
        return tickCount - actionStart;
    }

    public float actionProgress(float partialTick) {
        return Math.min(1.0F, (tickCount - actionStart + partialTick) / Math.max(1, actionLength(getAction())));
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (ACTION.equals(key) && level().isClientSide()) {
            actionStart = tickCount;
        }
    }

    public float blend(byte action, float partialTick) {
        return Mth.lerp(partialTick, blendO[action], blend[action]);
    }

    public float strike(float partialTick) {
        return strikeTicks <= 0 ? -1.0F : Mth.clamp(1.0F - (strikeTicks - partialTick) / strikeLength(), 0.0F, 1.0F);
    }

    public boolean strikeRight() {
        return strikeRight;
    }

    public float lift(float partialTick) {
        return Mth.lerp(partialTick, liftO, lift);
    }

    protected int strikeLength() {
        return 12;
    }

    @Override
    public void swing(InteractionHand hand) {
        super.swing(hand);
        if (level().isClientSide()) {
            strikeRight = !strikeRight;
            strikeTicks = strikeLength();
        }
    }

    @Override
    public void tick() {
        double before = getY();
        super.tick();
        if (!level().isClientSide()) {
            return;
        }
        byte action = getAction();
        for (int i = 1; i < blend.length; i++) {
            blendO[i] = blend[i];
            blend[i] = Mth.clamp(blend[i] + (i == action ? 0.34F : -0.2F), 0.0F, 1.0F);
        }
        liftO = lift;
        lift += ((float) (getY() - before) - lift) * 0.5F;
        if (strikeTicks > 0) {
            strikeTicks--;
        }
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
