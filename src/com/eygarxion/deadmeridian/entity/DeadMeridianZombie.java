package com.eygarxion.deadmeridian.entity;

import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.BodyRotationControl;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.pathfinder.PathType;


public abstract class DeadMeridianZombie extends Zombie {
    /** Kept by the client: what the body of this mob remembers of its last ticks. */
    public Object motion;
    /** Blows struck so far, as far as the client has seen them. */
    public int strikes;

    protected DeadMeridianZombie(EntityType<? extends Zombie> type, Level level) {
        super(type, level);
        setPathfindingMalus(PathType.DAMAGE_OTHER, 0.0F);
        setPathfindingMalus(PathType.DANGER_OTHER, 0.0F);
        setCanPickUpLoot(false);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType, SpawnGroupData groupData) {
        SpawnGroupData data = super.finalizeSpawn(level, difficulty, spawnType, new ZombieGroupData(false, false));
        setCanPickUpLoot(false);
        return data;
    }

    @Override
    protected void handleAttributes(float difficulty) {
    }

    @Override
    protected void randomizeReinforcementsChance() {
        getAttribute(Attributes.SPAWN_REINFORCEMENTS_CHANCE).setBaseValue(0.0);
    }

    @Override
    protected void populateDefaultEquipmentSlots(RandomSource random, DifficultyInstance difficulty) {
    }

    @Override
    protected boolean convertsInWater() {
        return false;
    }

    @Override
    protected boolean isSunSensitive() {
        return false;
    }

    @Override
    public boolean isBaby() {
        return false;
    }

    @Override
    public void setBaby(boolean baby) {
    }

    @Override
    protected boolean supportsBreakDoorGoal() {
        return false;
    }

    @Override
    public boolean canHoldItem(ItemStack stack) {
        return false;
    }

    @Override
    protected ItemStack getSkull() {
        return ItemStack.EMPTY;
    }

    @Override
    public void swing(InteractionHand hand) {
        super.swing(hand);
        if (level().isClientSide()) {
            strikes++;
        }
    }

    /** Whether the mob is doing something it has to face its target for. */
    protected boolean focused() {
        return false;
    }

    @Override
    protected BodyRotationControl createBodyControl() {
        return new CombatBodyControl(this);
    }

    /** Ticks the body stays after death. A boss needs longer to fall than the second vanilla grants. */
    public int corpseTicks() {
        return 20;
    }

    @Override
    protected void tickDeath() {
        if (corpseTicks() <= 20) {
            super.tickDeath();
        } else if (++deathTime >= corpseTicks() && !level().isClientSide() && !isRemoved()) {
            level().broadcastEntityEvent(this, EntityEvent.POOF);
            remove(RemovalReason.KILLED);
        }
    }
}
