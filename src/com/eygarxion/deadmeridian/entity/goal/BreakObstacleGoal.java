package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.block.WoodenBarricadeBlock;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.Threat;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import java.util.EnumSet;


public class BreakObstacleGoal extends Goal {
    private final Mob mob;
    private BlockPos obstacle;
    private int progress;
    private int needed;
    private int lastStage = -1;
    private int scanDelay;

    public BreakObstacleGoal(Mob mob) {
        this.mob = mob;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (--scanDelay > 0) {
            return false;
        }
        scanDelay = 10;
        LivingEntity target = mob.getTarget();
        if (target == null || !mob.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING) || mob.distanceToSqr(target) > 24.0 * 24.0) {
            return false;
        }
        boolean blocked = mob.horizontalCollision || mob.getNavigation().isDone() || mob.getNavigation().isStuck();
        if (!blocked) {
            return false;
        }
        obstacle = findObstacle(target);
        return obstacle != null;
    }

    private BlockPos findObstacle(LivingEntity target) {
        BlockPos found = findToward(target.position());
        Path path = mob.getNavigation().getPath();
        if (found == null && path != null && !path.isDone()) {
            found = findToward(path.getNextEntityPos(mob));
        }
        return found;
    }

    private BlockPos findToward(Vec3 point) {
        Vec3 toward = point.subtract(mob.position()).multiply(1.0, 0.0, 1.0);
        if (toward.lengthSqr() < 1.0E-4) {
            return null;
        }
        toward = toward.normalize();
        for (double lift : new double[]{0.4, 1.4}) {
            Vec3 from = mob.position().add(0.0, lift, 0.0);
            BlockPos pos = BlockPos.containing(from);
            if (breakable(pos) && mob.level().getBlockState(pos).getCollisionShape(mob.level(), pos).clip(from, from.add(toward), pos) != null) {
                return pos;
            }
        }
        for (double step : new double[]{0.7, 1.2, 1.7}) {
            for (double lift : new double[]{0.4, 1.4}) {
                BlockPos pos = BlockPos.containing(mob.position().add(toward.scale(step)).add(0.0, lift, 0.0));
                if (breakable(pos)) {
                    return pos;
                }
            }
        }
        return null;
    }

    private boolean breakable(BlockPos pos) {
        Level level = mob.level();
        BlockState state = level.getBlockState(pos);
        return state.is(ModTags.ZOMBIE_BREAKABLE) && !WoodenBarricadeBlock.isBarricaded(level, pos);
    }

    @Override
    public void start() {
        progress = 0;
        lastStage = -1;
        BlockState state = mob.level().getBlockState(obstacle);
        needed = (int) Mth.clamp(state.getDestroySpeed(mob.level(), obstacle) * 60.0F * (float) Threat.obstacle(mob), 30.0F, 320.0F);
        mob.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        return obstacle != null && progress < needed && mob.getTarget() != null && breakable(obstacle)
                && mob.distanceToSqr(Vec3.atCenterOf(obstacle)) < 3.2 * 3.2;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        Level level = mob.level();
        mob.getLookControl().setLookAt(Vec3.atCenterOf(obstacle));
        progress++;
        BlockState state = level.getBlockState(obstacle);
        boolean wooden = state.getSoundType(level, obstacle, mob) == SoundType.WOOD;
        if (progress % 18 == 0) {
            mob.swing(InteractionHand.MAIN_HAND);
            if (wooden) {
                level.levelEvent(1019, obstacle, 0);
            } else {
                level.playSound(null, obstacle, SoundEvents.GLASS_HIT, mob.getSoundSource(), 1.0F, 0.8F);
            }
        }
        int stage = (int) (progress / (float) needed * 10.0F);
        if (stage != lastStage) {
            level.destroyBlockProgress(mob.getId(), obstacle, stage);
            lastStage = stage;
        }
        if (progress >= needed) {
            level.destroyBlock(obstacle, wooden, mob);
            if (wooden) {
                level.levelEvent(1021, obstacle, 0);
            }
        }
    }

    @Override
    public void stop() {
        if (obstacle != null) {
            mob.level().destroyBlockProgress(mob.getId(), obstacle, -1);
        }
        obstacle = null;
    }
}
