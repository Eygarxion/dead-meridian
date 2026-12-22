package com.eygarxion.deadmeridian.entity.projectile;

import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;


public abstract class BouncingThrowable extends ThrowableItemProjectile {
    private static final EntityDataAccessor<Boolean> RESTING = SynchedEntityData.defineId(BouncingThrowable.class, EntityDataSerializers.BOOLEAN);

    protected int age;

    protected BouncingThrowable(EntityType<? extends BouncingThrowable> type, Level level) {
        super(type, level);
    }

    protected BouncingThrowable(EntityType<? extends BouncingThrowable> type, LivingEntity owner, Level level) {
        super(type, owner, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(RESTING, false);
    }

    public boolean isResting() {
        return entityData.get(RESTING);
    }

    @Override
    public void tick() {
        if (!level().isClientSide() && isResting() && level().noCollision(this, getBoundingBox().move(0.0, -0.06, 0.0))) {
            entityData.set(RESTING, false);
            setNoGravity(false);
        }
        super.tick();
        age++;
        if (!level().isClientSide() && isAlive()) {
            fuseTick();
        }
    }

    protected abstract void fuseTick();

    @Override
    protected void onHitBlock(BlockHitResult hit) {
        super.onHitBlock(hit);
        Vec3 motion = getDeltaMovement();
        Direction face = hit.getDirection();
        Vec3 at = hit.getLocation();
        if (face == Direction.UP && Math.abs(motion.y) < 0.16) {
            setPos(at.x, at.y, at.z);
            setDeltaMovement(Vec3.ZERO);
            setNoGravity(true);
            entityData.set(RESTING, true);
            return;
        }
        double x = face.getAxis() == Direction.Axis.X ? -motion.x * 0.35 : motion.x * 0.6;
        double y = face.getAxis() == Direction.Axis.Y ? -motion.y * 0.35 : motion.y * 0.6;
        double z = face.getAxis() == Direction.Axis.Z ? -motion.z * 0.35 : motion.z * 0.6;
        setPos(at.x + face.getStepX() * 0.05, at.y + face.getStepY() * 0.05, at.z + face.getStepZ() * 0.05);
        setDeltaMovement(x, y, z);
        if (motion.lengthSqr() > 0.02) {
            playSound(SoundEvents.CHAIN_HIT, 0.5F, 1.4F + random.nextFloat() * 0.3F);
        }
    }

    @Override
    protected void onHitEntity(EntityHitResult hit) {
        setDeltaMovement(getDeltaMovement().scale(-0.2));
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Age", age);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        age = tag.getInt("Age");
    }
}
