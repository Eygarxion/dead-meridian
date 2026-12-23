package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;


public class SmokeGrenade extends BouncingThrowable {
    public static final int DURATION = 420;
    public static final float MAX_RADIUS = 6.0F;
    private static final int GROW = 50;
    private static final int FADE = 80;

    private static final int UNLIT = Integer.MIN_VALUE;
    private static final EntityDataAccessor<Integer> SMOKE_START = SynchedEntityData.defineId(SmokeGrenade.class, EntityDataSerializers.INT);

    public SmokeGrenade(EntityType<? extends SmokeGrenade> type, Level level) {
        super(type, level);
    }

    public SmokeGrenade(Level level, LivingEntity owner) {
        super(ModEntities.SMOKE_GRENADE.get(), owner, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(SMOKE_START, UNLIT);
    }

    @Override
    protected Item getDefaultItem() {
        return ModWeapons.SMOKE_GRENADE.get();
    }

    private int clock() {
        return (int) level().getGameTime();
    }

    public float smokeAge(float partialTick) {
        int start = entityData.get(SMOKE_START);
        return start == UNLIT ? -1.0F : clock() - start + partialTick;
    }

    public float cloudRadius(float partialTick) {
        float t = smokeAge(partialTick);
        if (t < 0.0F) {
            return 0.0F;
        }
        float grow = Mth.clamp(t / GROW, 0.0F, 1.0F);
        return MAX_RADIUS * (1.0F - (1.0F - grow) * (1.0F - grow));
    }

    public float cloudDensity(float partialTick) {
        float t = smokeAge(partialTick);
        if (t < 0.0F) {
            return 0.0F;
        }
        return Mth.clamp((DURATION - t) / FADE, 0.0F, 1.0F) * Mth.clamp(t / 12.0F, 0.0F, 1.0F);
    }

    public float densityAt(Vec3 point, float partialTick) {
        float radius = cloudRadius(partialTick);
        if (radius <= 0.0F) {
            return 0.0F;
        }
        double dy = point.y - getY();
        if (dy < -0.8 || dy > radius * 0.85 + 0.6) {
            return 0.0F;
        }
        double flat = Math.sqrt(Mth.square(point.x - getX()) + Mth.square(point.z - getZ()));
        return cloudDensity(partialTick) * (float) Mth.clamp((radius - flat) / 0.8, 0.0, 1.0);
    }

    @Override
    public AABB getBoundingBoxForCulling() {
        return super.getBoundingBoxForCulling().inflate(MAX_RADIUS + 2.0);
    }

    @Override
    protected void fuseTick() {
        int start = entityData.get(SMOKE_START);
        if (start == UNLIT) {
            if (isResting() || age > 60) {
                entityData.set(SMOKE_START, clock());
                level().playSound(null, getX(), getY(), getZ(), SoundEvents.FIRE_EXTINGUISH, SoundSource.NEUTRAL, 1.2F, 0.6F);
            }
            return;
        }
        int t = clock() - start;
        if (t % 45 == 0 && t < DURATION - FADE) {
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.FIRE_EXTINGUISH, SoundSource.NEUTRAL, 0.5F, 0.5F);
        }
        if (t % 5 == 0) {
            blind();
        }
        if (t >= DURATION) {
            discard();
        }
    }

    private void blind() {
        float radius = cloudRadius(0.0F);
        for (LivingEntity entity : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(radius + 1.0))) {
            if (densityAt(entity.getEyePosition(), 0.0F) < 0.25F && densityAt(entity.position().add(0.0, 0.3, 0.0), 0.0F) < 0.25F) {
                continue;
            }
            entity.addEffect(new MobEffectInstance(ModEffects.SMOKE_BLIND, 30, 0, false, false, true));
            if (entity instanceof Mob mob) {
                mob.setTarget(null);
            }
        }
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        int start = entityData.get(SMOKE_START);
        tag.putInt("Smoke", start == UNLIT ? -1 : clock() - start);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        int smoke = tag.getInt("Smoke");
        if (tag.contains("Smoke") && smoke >= 0) {
            entityData.set(SMOKE_START, clock() - smoke);
        }
    }
}
