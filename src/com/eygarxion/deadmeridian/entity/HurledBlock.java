package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.registry.ModEntities;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;


public class HurledBlock extends ThrowableProjectile {
    private static final EntityDataAccessor<BlockState> BLOCK = SynchedEntityData.defineId(HurledBlock.class, EntityDataSerializers.BLOCK_STATE);
    private static final double GRAVITY = 0.05;
    private static final float IMPACT_DAMAGE = 11.0F;

    public HurledBlock(EntityType<? extends HurledBlock> type, Level level) {
        super(type, level);
    }

    public HurledBlock(Level level, LivingEntity owner, BlockState state) {
        super(ModEntities.HURLED_BLOCK.get(), owner, level);
        entityData.set(BLOCK, state);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(BLOCK, Blocks.COBBLESTONE.defaultBlockState());
    }

    public BlockState getBlockState() {
        return entityData.get(BLOCK);
    }

    public void aimAt(Vec3 point) {
        Vec3 offset = point.subtract(position());
        double flat = Math.sqrt(offset.x * offset.x + offset.z * offset.z);
        int ticks = Mth.clamp((int) Math.round(flat / 1.1) + 6, 10, 34);
        double speed = flat * 0.01 / (1.0 - Math.pow(0.99, ticks));
        double vx = flat < 1.0E-4 ? 0.0 : offset.x / flat * speed;
        double vz = flat < 1.0E-4 ? 0.0 : offset.z / flat * speed;
        setDeltaMovement(vx, solveVertical(offset.y, ticks), vz);
    }

    private static double solveVertical(double rise, int ticks) {
        double low = -2.0;
        double high = 4.0;
        for (int i = 0; i < 40; i++) {
            double mid = (low + high) * 0.5;
            double y = 0.0;
            double v = mid;
            for (int t = 0; t < ticks; t++) {
                y += v;
                v = v * 0.99 - GRAVITY;
            }
            if (y < rise) {
                low = mid;
            } else {
                high = mid;
            }
        }
        return (low + high) * 0.5;
    }

    @Override
    protected double getDefaultGravity() {
        return GRAVITY;
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        result.getEntity().hurt(damageSources().mobProjectile(this, getOwner() instanceof LivingEntity owner ? owner : null), IMPACT_DAMAGE);
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (level() instanceof ServerLevel level) {
            BlockState state = getBlockState();
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), getX(), getY() + 0.5, getZ(), 60, 0.5, 0.5, 0.5, 0.15);
            level.playSound(null, blockPosition(), state.getSoundType().getBreakSound(), getSoundSource(), 1.6F, 0.7F);
            discard();
        }
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.put("BlockState", NbtUtils.writeBlockState(getBlockState()));
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(BLOCK, NbtUtils.readBlockState(level().holderLookup(Registries.BLOCK), tag.getCompound("BlockState")));
    }
}
