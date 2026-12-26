package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.entity.Meltdown;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.world.RadiationEvents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.AreaEffectCloud;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

public class RadSludge extends ThrowableProjectile {
    public static final double GRAVITY = 0.05;

    public RadSludge(EntityType<? extends RadSludge> type, Level level) {
        super(type, level);
    }

    public RadSludge(Level level, LivingEntity owner) {
        super(ModEntities.RAD_SLUDGE.get(), owner, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
    }

    @Override
    protected double getDefaultGravity() {
        return GRAVITY;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) {
            for (int i = 0; i < 4; i++) {
                level().addParticle(Meltdown.GLOW, getX() + (random.nextDouble() - 0.5) * 0.4, getY() + (random.nextDouble() - 0.5) * 0.4,
                        getZ() + (random.nextDouble() - 0.5) * 0.4, 0.0, 0.0, 0.0);
            }
            level().addParticle(ParticleTypes.ITEM_SLIME, getX(), getY(), getZ(), 0.0, 0.0, 0.0);
        }
        if (tickCount > 100) {
            discard();
        }
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (level() instanceof ServerLevel server && !isRemoved()) {
            Vec3 at = result.getLocation();
            server.playSound(null, at.x, at.y, at.z, ModSounds.ACID_SPLASH.get(), SoundSource.HOSTILE, 1.4F, 0.7F);
            server.sendParticles(Meltdown.GLOW, at.x, at.y + 0.3, at.z, 50, 1.0, 0.3, 1.0, 0.0);
            for (LivingEntity hit : server.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(2.5),
                    e -> e != getOwner() && e.isAlive())) {
                hit.hurt(damageSources().mobProjectile(this, getOwner() instanceof LivingEntity living ? living : null), 6.0F);
                if (hit instanceof ServerPlayer player) {
                    RadiationEvents.irradiate(player, 15);
                }
            }
            AreaEffectCloud cloud = new AreaEffectCloud(server, at.x, Math.floor(at.y + 0.05), at.z);
            if (getOwner() instanceof LivingEntity living) {
                cloud.setOwner(living);
            }
            cloud.setParticle(Meltdown.GLOW);
            cloud.setRadius(2.6F);
            cloud.setWaitTime(5);
            cloud.setDuration(160);
            cloud.setRadiusPerTick(-cloud.getRadius() / cloud.getDuration());
            cloud.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0));
            cloud.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 120, 0));
            server.addFreshEntity(cloud);
            discard();
        }
    }
}
