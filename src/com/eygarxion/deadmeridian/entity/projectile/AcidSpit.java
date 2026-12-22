package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.AreaEffectCloud;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;


public class AcidSpit extends ThrowableProjectile {
    public static final DustParticleOptions DROP = new DustParticleOptions(new Vector3f(0.62F, 0.92F, 0.22F), 1.3F);
    private static final float DAMAGE = 4.0F;

    public AcidSpit(EntityType<? extends AcidSpit> type, Level level) {
        super(type, level);
    }

    public AcidSpit(Level level, LivingEntity owner) {
        super(ModEntities.ACID_SPIT.get(), owner, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
    }

    @Override
    protected double getDefaultGravity() {
        return 0.045;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) {
            Vec3 motion = getDeltaMovement();
            for (int i = 0; i < 3; i++) {
                double t = i / 3.0;
                level().addParticle(DROP, getX() - motion.x * t, getY() - motion.y * t, getZ() - motion.z * t, 0.0, 0.0, 0.0);
            }
            if (random.nextInt(2) == 0) {
                level().addParticle(ParticleTypes.ITEM_SLIME, getX(), getY(), getZ(), 0.0, 0.0, 0.0);
            }
        }
        if (tickCount > 100) {
            discard();
        }
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        Entity owner = getOwner();
        if (result.getEntity() == owner) {
            return;
        }
        result.getEntity().hurt(damageSources().mobProjectile(this, owner instanceof LivingEntity living ? living : null), DAMAGE);
        if (result.getEntity() instanceof LivingEntity living) {
            living.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0), this);
        }
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (level() instanceof ServerLevel server && !isRemoved()) {
            splash(server, result.getLocation());
            discard();
        }
    }

    private void splash(ServerLevel server, Vec3 at) {
        server.playSound(null, at.x, at.y, at.z, ModSounds.ACID_SPLASH.get(), SoundSource.HOSTILE, 1.0F, 0.9F + random.nextFloat() * 0.2F);
        server.sendParticles(DROP, at.x, at.y + 0.2, at.z, 30, 0.6, 0.2, 0.6, 0.0);
        server.sendParticles(ParticleTypes.ITEM_SLIME, at.x, at.y + 0.2, at.z, 14, 0.5, 0.2, 0.5, 0.1);
        AreaEffectCloud cloud = new AreaEffectCloud(server, at.x, Math.floor(at.y + 0.05), at.z);
        if (getOwner() instanceof LivingEntity living) {
            cloud.setOwner(living);
        }
        cloud.setParticle(DROP);
        cloud.setRadius(2.0F);
        cloud.setRadiusOnUse(-0.25F);
        cloud.setWaitTime(4);
        cloud.setDuration(120);
        cloud.setRadiusPerTick(-cloud.getRadius() / cloud.getDuration());
        cloud.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0));
        server.addFreshEntity(cloud);
    }
}
