package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.entity.goal.AbominationCombatGoal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.util.Optional;

public class Abomination extends Boss {
    public static final byte ACTION_SLAM = 1;
    public static final byte ACTION_GRAB = 2;
    public static final byte ACTION_RIP = 3;
    public static final byte ACTION_ROAR = 4;
    public static final byte ACTION_QUAKE = 5;

    private static final EntityDataAccessor<Optional<BlockState>> HELD_BLOCK = SynchedEntityData.defineId(Abomination.class,
            EntityDataSerializers.OPTIONAL_BLOCK_STATE);

    public Abomination(EntityType<? extends Abomination> type, Level level) {
        super(type, level, "abomination", BossEvent.BossBarColor.RED, 60);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 450.0)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.ATTACK_DAMAGE, 14.0)
                .add(Attributes.ATTACK_KNOCKBACK, 1.6)
                .add(Attributes.ARMOR, 22.0)
                .add(Attributes.ARMOR_TOUGHNESS, 12.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.FOLLOW_RANGE, 48.0)
                .add(Attributes.STEP_HEIGHT, 1.5);
    }

    public static boolean checkSpawnRules(EntityType<? extends Monster> type, ServerLevelAccessor level, MobSpawnType spawnType, BlockPos pos,
            RandomSource random) {
        return Monster.checkMonsterSpawnRules(type, level, spawnType, pos, random) && level.canSeeSky(pos) && random.nextInt(3) == 0;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(HELD_BLOCK, Optional.empty());
    }

    @Override
    protected Goal combatGoal() {
        return new AbominationCombatGoal(this);
    }

    @Override
    public int corpseTicks() {
        return 50;
    }

    public Optional<BlockState> getHeldBlock() {
        return entityData.get(HELD_BLOCK);
    }

    public void setHeldBlock(BlockState state) {
        entityData.set(HELD_BLOCK, Optional.ofNullable(state).filter(s -> !s.is(Blocks.AIR)));
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit) {
            playSound(ModSounds.ABOMINATION_ATTACK.get(), 1.6F, 1.0F);
        }
        return hit;
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(ModSounds.ABOMINATION_STEP.get(), 0.9F, 1.0F);
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.ABOMINATION_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.ABOMINATION_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.ABOMINATION_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
