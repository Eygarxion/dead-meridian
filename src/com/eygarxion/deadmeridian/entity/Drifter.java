package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.DrifterCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.InteractionHand;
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


public class Drifter extends DeadMeridianZombie {
    public static final byte ACTION_NONE = 0;
    public static final byte ACTION_DASH = 1;
    public static final byte ACTION_CROUCH = 2;
    public static final byte ACTION_LEAP = 3;
    public static final byte ACTION_CLING = 4;
    public static final byte ACTION_SCREAM = 5;
    public static final byte ACTION_FLURRY = 6;
    public static final int FLURRY_TICKS = 40;
    public static final int CROUCH_TICKS = 10;
    public static final int SCREAM_TICKS = 34;
    public static final int STRIKE_TICKS = 12;

    private static final EntityDataAccessor<Byte> ACTION = SynchedEntityData.defineId(Drifter.class, EntityDataSerializers.BYTE);

    private final ServerBossEvent bossEvent = new ServerBossEvent(Component.translatable("entity.deadmeridian.drifter"),
            BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10);
    private int actionStart;
    private final float[] blend = new float[7];
    private final float[] blendO = new float[7];
    private int strikeTicks;
    private boolean strikeRight;
    private float lift;
    private float liftO;

    public Drifter(EntityType<? extends Drifter> type, Level level) {
        super(type, level);
        xpReward = 60;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 420.0)
                .add(Attributes.MOVEMENT_SPEED, 0.33)
                .add(Attributes.ATTACK_DAMAGE, 9.0)
                .add(Attributes.ATTACK_KNOCKBACK, 0.6)
                .add(Attributes.ARMOR, 14.0)
                .add(Attributes.ARMOR_TOUGHNESS, 6.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                .add(Attributes.FOLLOW_RANGE, 48.0)
                .add(Attributes.STEP_HEIGHT, 1.5)
                .add(Attributes.SAFE_FALL_DISTANCE, 40.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ACTION, ACTION_NONE);
    }

    @Override
    protected void addBehaviourGoals() {
        goalSelector.addGoal(2, new DrifterCombatGoal(this));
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
        int length = switch (getAction()) {
            case ACTION_CROUCH -> CROUCH_TICKS;
            case ACTION_SCREAM -> SCREAM_TICKS;
            case ACTION_FLURRY -> FLURRY_TICKS;
            default -> 20;
        };
        return Math.min(1.0F, (tickCount - actionStart + partialTick) / length);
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
        return strikeTicks <= 0 ? -1.0F : Mth.clamp(1.0F - (strikeTicks - partialTick) / STRIKE_TICKS, 0.0F, 1.0F);
    }

    public boolean strikeRight() {
        return strikeRight;
    }

    public float lift(float partialTick) {
        return Mth.lerp(partialTick, liftO, lift);
    }

    @Override
    public void swing(InteractionHand hand) {
        super.swing(hand);
        if (level().isClientSide()) {
            strikeRight = !strikeRight;
            strikeTicks = STRIKE_TICKS;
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
        if (isNoGravity() && getAction() != ACTION_CLING) {
            setNoGravity(false);
        }
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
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
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit) {
            playSound(ModSounds.DRIFTER_ATTACK.get(), 1.4F, 0.9F + random.nextFloat() * 0.2F);
        }
        return hit;
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return getAction() == ACTION_NONE ? ModSounds.DRIFTER_AMBIENT.get() : null;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.DRIFTER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.DRIFTER_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 1.8F;
    }
}
