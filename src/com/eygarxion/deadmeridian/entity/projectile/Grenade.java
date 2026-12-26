package com.eygarxion.deadmeridian.entity.projectile;

import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class Grenade extends BouncingThrowable {
    private static final int FUSE = 70;
    private static final float POWER = 4.0F;
    private static final int MAX_BROKEN = 5;

    public Grenade(EntityType<? extends Grenade> type, Level level) {
        super(type, level);
    }

    public Grenade(Level level, LivingEntity owner) {
        super(ModEntities.GRENADE.get(), owner, level);
    }

    @Override
    protected Item getDefaultItem() {
        return ModWeapons.GRENADE.get();
    }

    @Override
    protected void fuseTick() {
        if (age >= FUSE) {
            detonate();
        }
    }

    private void detonate() {
        Vec3 center = position().add(0.0, 0.2, 0.0);
        level().explode(this, damageSources().explosion(this, getOwner()), null, center.x, center.y, center.z, POWER, false,
                Level.ExplosionInteraction.NONE);
        breakNearbyBlocks(center);
        discard();
    }

    private void breakNearbyBlocks(Vec3 center) {
        BlockPos origin = BlockPos.containing(center);
        List<BlockPos> candidates = new ArrayList<>();
        for (BlockPos pos : BlockPos.betweenClosed(origin.offset(-2, -2, -2), origin.offset(2, 2, 2))) {
            BlockState state = level().getBlockState(pos);
            if (state.isAir() || !state.getFluidState().isEmpty() || state.getDestroySpeed(level(), pos) < 0.0F
                    || state.getBlock().getExplosionResistance() > 6.0F || Vec3.atCenterOf(pos).distanceTo(center) > 2.6) {
                continue;
            }
            candidates.add(pos.immutable());
        }
        candidates.sort(Comparator.comparingDouble(pos -> Vec3.atCenterOf(pos).distanceToSqr(center)));
        for (BlockPos pos : candidates.subList(0, Math.min(MAX_BROKEN, candidates.size()))) {
            level().destroyBlock(pos, true, this);
        }
    }
}
