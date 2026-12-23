package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.EventHooks;


public class Molotov extends ThrowableItemProjectile {
    private static final double RADIUS = 2.6;

    public Molotov(EntityType<? extends Molotov> type, Level level) {
        super(type, level);
    }

    public Molotov(Level level, LivingEntity owner) {
        super(ModEntities.MOLOTOV.get(), owner, level);
    }

    @Override
    protected Item getDefaultItem() {
        return ModWeapons.MOLOTOV.get();
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (level() instanceof ServerLevel server) {
            shatter(server, result.getLocation());
            discard();
        }
    }

    private void shatter(ServerLevel server, Vec3 at) {
        server.playSound(null, at.x, at.y, at.z, SoundEvents.GLASS_BREAK, SoundSource.NEUTRAL, 1.2F, 0.9F);
        if (isInWater() || !server.getFluidState(BlockPos.containing(at)).isEmpty()) {
            server.playSound(null, at.x, at.y, at.z, SoundEvents.FIRE_EXTINGUISH, SoundSource.NEUTRAL, 0.8F, 1.0F);
            return;
        }
        server.playSound(null, at.x, at.y, at.z, SoundEvents.FIRECHARGE_USE, SoundSource.NEUTRAL, 1.2F, 0.8F);
        server.sendParticles(ParticleTypes.FLAME, at.x, at.y + 0.3, at.z, 60, 1.2, 0.3, 1.2, 0.05);
        server.sendParticles(ParticleTypes.LARGE_SMOKE, at.x, at.y + 0.5, at.z, 20, 1.0, 0.4, 1.0, 0.02);
        if (!(getOwner() instanceof Mob) || EventHooks.canEntityGrief(server, getOwner())) {
            spread(server, BlockPos.containing(at));
        }
        for (LivingEntity entity : server.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(RADIUS + 0.5))) {
            if (entity.distanceToSqr(at) <= (RADIUS + 0.5) * (RADIUS + 0.5)) {
                entity.igniteForSeconds(8.0F);
            }
        }
    }

    private static void spread(ServerLevel server, BlockPos center) {
        int r = (int) Math.ceil(RADIUS);
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                if (dx * dx + dz * dz > RADIUS * RADIUS) {
                    continue;
                }
                for (int dy = 2; dy >= -2; dy--) {
                    BlockPos pos = center.offset(dx, dy, dz);
                    if (server.isEmptyBlock(pos) && BaseFireBlock.canBePlacedAt(server, pos, Direction.UP)
                            && !server.isEmptyBlock(pos.below())) {
                        server.setBlockAndUpdate(pos, BaseFireBlock.getState(server, pos));
                        break;
                    }
                }
            }
        }
    }
}
