package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModTags;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.Vec3;


public class SpikedBarrelBlock extends CoverBlock {
    public static final MapCodec<SpikedBarrelBlock> CODEC = simpleCodec(SpikedBarrelBlock::new);
    private static final float DAMAGE = 18.0F;

    public SpikedBarrelBlock(Properties properties) {
        super(properties, BlockShapes.horizontal(new double[]{1, 0, 1, 15, 15, 15}), BlockShapes.horizontal(new double[]{1, 0, 1, 15, 15, 15}));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity) {
        if (level.isClientSide() || !(entity instanceof LivingEntity living) || living.invulnerableTime > 0
                || living instanceof Player player && (player.isCreative() || player.isSpectator())) {
            return;
        }
        if (living.hurt(ModTags.damage(level, ModTags.SPIKED_BARREL), DAMAGE)) {
            Vec3 away = living.position().subtract(Vec3.atBottomCenterOf(pos)).multiply(1.0, 0.0, 1.0);
            if (away.lengthSqr() < 1.0E-4) {
                away = new Vec3(1.0, 0.0, 0.0);
            }
            away = away.normalize();
            living.knockback(0.9, -away.x, -away.z);
            level.playSound(null, pos, SoundEvents.PLAYER_ATTACK_STRONG, SoundSource.BLOCKS, 0.8F, 0.7F);
        }
    }

    @Override
    public PathType getBlockPathType(BlockState state, BlockGetter level, BlockPos pos, Mob mob) {
        return PathType.DAMAGE_OTHER;
    }

    @Override
    public PathType getAdjacentBlockPathType(BlockState state, BlockGetter level, BlockPos pos, Mob mob,
                                                                                  PathType original) {
        return original == PathType.OPEN ? PathType.DANGER_OTHER : original;
    }
}
