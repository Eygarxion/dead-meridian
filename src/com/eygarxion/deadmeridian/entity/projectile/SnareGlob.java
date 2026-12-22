package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.entity.Snare;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;


public class SnareGlob extends ThrowableProjectile {
    public static final double GRAVITY = 0.02;
    public static final DustParticleOptions STRAND = new DustParticleOptions(new Vector3f(0.86F, 0.92F, 0.8F), 1.0F);

    public SnareGlob(EntityType<? extends SnareGlob> type, Level level) {
        super(type, level);
    }

    public SnareGlob(Level level, LivingEntity owner) {
        super(ModEntities.SNARE_GLOB.get(), owner, level);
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
            Vec3 motion = getDeltaMovement();
            for (int i = 0; i < 4; i++) {
                double t = i / 4.0;
                level().addParticle(STRAND, getX() - motion.x * t, getY() - motion.y * t, getZ() - motion.z * t, 0.0, 0.0, 0.0);
            }
            if (getOwner() != null && tickCount % 2 == 0) {
                Vec3 from = getOwner().getEyePosition();
                Vec3 to = position();
                for (int i = 1; i < 8; i++) {
                    Vec3 at = from.lerp(to, i / 8.0);
                    level().addParticle(STRAND, at.x, at.y, at.z, 0.0, 0.0, 0.0);
                }
            }
        }
        if (tickCount > 60) {
            discard();
        }
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        if (getOwner() instanceof Snare snare && result.getEntity() instanceof LivingEntity living && living != snare) {
            snare.catchTarget(living);
        }
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (level() instanceof ServerLevel server && !isRemoved()) {
            Vec3 at = result.getLocation();
            server.playSound(null, at.x, at.y, at.z, ModSounds.SNARE_SPLAT.get(), SoundSource.HOSTILE, 1.0F, 0.9F + random.nextFloat() * 0.2F);
            server.sendParticles(STRAND, at.x, at.y + 0.2, at.z, 24, 0.4, 0.3, 0.4, 0.0);
            server.sendParticles(ParticleTypes.ITEM_SLIME, at.x, at.y + 0.2, at.z, 10, 0.3, 0.2, 0.3, 0.05);
            discard();
        }
    }
}
