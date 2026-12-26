package com.eygarxion.deadmeridian.entity.goal;

import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

public class BossBreachGoal extends Goal {
    private static final int CHECK = 5;
    private static final int PATIENCE = 30;
    private static final int SMASH_EVERY = 8;
    private static final int PER_SMASH = 4;
    private static final int MAX_TICKS = 160;
    private static final double RANGE = 40.0;
    private static final float MAX_HARDNESS = 3.0F;
    private static final Set<SoundType> SOFT = Set.of(SoundType.WOOL, SoundType.WOOD, SoundType.GLASS, SoundType.GRASS, SoundType.BAMBOO_WOOD,
            SoundType.CHERRY_WOOD, SoundType.NETHER_WOOD, SoundType.SCAFFOLDING, SoundType.AZALEA_LEAVES, SoundType.CHERRY_LEAVES, SoundType.LADDER,
            SoundType.BAMBOO, SoundType.CROP, SoundType.HARD_CROP, SoundType.VINE, SoundType.MOSS, SoundType.MOSS_CARPET);
    private final Mob boss;
    private Vec3 last = Vec3.ZERO;
    private int idle;
    private int ticks;

    public BossBreachGoal(Mob boss) {
        this.boss = boss;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (boss.tickCount % CHECK != 0) {
            return false;
        }
        LivingEntity target = boss.getTarget();
        if (target == null || !target.isAlive() || !boss.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) {
            idle = 0;
            return false;
        }
        double distance = boss.distanceTo(target);
        double reach = boss.getBbWidth() * 0.5 + target.getBbWidth() * 0.5 + 2.5;
        if (distance > RANGE || distance < reach) {
            idle = 0;
            return false;
        }
        if (boss.position().distanceToSqr(last) > 0.25) {
            last = boss.position();
            idle = 0;
            return false;
        }
        idle += CHECK;
        return idle >= PATIENCE && !obstacles(target).isEmpty();
    }

    @Override
    public void start() {
        ticks = 0;
        boss.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        LivingEntity target = boss.getTarget();
        return ticks < MAX_TICKS && target != null && target.isAlive() && !obstacles(target).isEmpty();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        LivingEntity target = boss.getTarget();
        if (target == null) {
            return;
        }
        boss.getLookControl().setLookAt(target, 30.0F, 30.0F);
        if (ticks % SMASH_EVERY != 0) {
            return;
        }
        List<BlockPos> found = obstacles(target);
        if (found.isEmpty()) {
            return;
        }
        boss.swing(InteractionHand.MAIN_HAND);
        Level level = boss.level();
        for (int i = 0; i < Math.min(PER_SMASH, found.size()); i++) {
            level.destroyBlock(found.get(i), false, boss);
        }
    }

    @Override
    public void stop() {
        idle = 0;
        last = boss.position();
    }

    private List<BlockPos> obstacles(LivingEntity target) {
        Vec3 toward = target.position().subtract(boss.position()).multiply(1.0, 0.0, 1.0);
        if (toward.lengthSqr() < 1.0E-4) {
            return List.of();
        }
        toward = toward.normalize();
        Vec3 side = new Vec3(-toward.z, 0.0, toward.x);
        double half = boss.getBbWidth() * 0.5;
        double height = boss.getBbHeight();
        Set<BlockPos> found = new LinkedHashSet<>();
        for (double ahead = half + 0.4; ahead <= half + 1.6; ahead += 0.6) {
            for (double lift = 0.1; lift <= height + 0.4; lift += 0.5) {
                for (double across = -half - 0.3; across <= half + 0.3; across += 0.5) {
                    BlockPos pos = BlockPos.containing(boss.position().add(toward.scale(ahead)).add(side.scale(across)).add(0.0, lift, 0.0));
                    if (soft(pos)) {
                        found.add(pos);
                    }
                }
            }
        }
        return new ArrayList<>(found);
    }

    private boolean soft(BlockPos pos) {
        Level level = boss.level();
        BlockState state = level.getBlockState(pos);
        if (state.isAir() || state.hasBlockEntity() || state.getCollisionShape(level, pos).isEmpty()) {
            return false;
        }
        float hardness = state.getDestroySpeed(level, pos);
        return hardness >= 0.0F && hardness <= MAX_HARDNESS && SOFT.contains(state.getSoundType(level, pos, boss));
    }
}
