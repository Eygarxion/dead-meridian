package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import com.eygarxion.deadmeridian.world.Disguise;
import com.eygarxion.deadmeridian.world.NoiseKind;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import org.joml.Vector3f;

public class PipeBomb extends BouncingThrowable {
    private static final int FUSE = 200;
    private static final float POWER = 3.2F;
    private static final double LURE_RADIUS = 36.0;
    private static final DustParticleOptions BLINK = new DustParticleOptions(new Vector3f(1.0F, 0.1F, 0.08F), 1.2F);

    public PipeBomb(EntityType<? extends PipeBomb> type, Level level) {
        super(type, level);
    }

    public PipeBomb(Level level, LivingEntity owner) {
        super(ModEntities.PIPE_BOMB.get(), owner, level);
    }

    @Override
    protected Item getDefaultItem() {
        return ModWeapons.PIPE_BOMB.get();
    }

    @Override
    protected void fuseTick() {
        int left = FUSE - age;
        int interval = left > 60 ? 20 : left > 20 ? 10 : 4;
        if (age % interval == 0) {
            level().playSound(null, getX(), getY(), getZ(), SoundEvents.NOTE_BLOCK_BIT.value(), SoundSource.NEUTRAL, 2.5F, 1.9F);
            ((ServerLevel) level()).sendParticles(BLINK, getX(), getY() + 0.15, getZ(), 2, 0.02, 0.02, 0.02, 0.0);
        }
        if (age % 10 == 0) {
            lure();
        }
        if (age >= FUSE) {
            level().explode(this, damageSources().explosion(this, getOwner()), null, getX(), getY() + 0.2, getZ(), POWER, false,
                    Level.ExplosionInteraction.NONE);
            discard();
        }
    }

    private void lure() {
        if (getOwner() instanceof ServerPlayer thrower) {
            Disguise.heard(thrower, position(), NoiseKind.PIPE_BOMB);
        }
        for (Mob mob : level().getEntitiesOfClass(Mob.class, getBoundingBox().inflate(LURE_RADIUS),
                mob -> mob.isAlive() && mob.getType().is(ModTags.ZOMBIES))) {
            if (mob.distanceToSqr(this) > LURE_RADIUS * LURE_RADIUS) {
                continue;
            }
            mob.setTarget(null);
            mob.getNavigation().moveTo(getX(), getY(), getZ(), 1.2);
        }
    }
}
