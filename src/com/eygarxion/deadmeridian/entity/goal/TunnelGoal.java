package com.eygarxion.deadmeridian.entity.goal;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.EventHooks;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

public class TunnelGoal extends Goal {
    public static final int CEILING = 50;
    private static final float MAX_HARDNESS = 10.0F;
    private static final float SLOWNESS = 90.0F;
    private static final double RANGE = 32.0;

    private final Mob mob;
    private BlockPos block;
    private int progress;
    private int needed;
    private int lastStage = -1;
    private int scanDelay;
    private int stuck;
    private Vec3 lastPos;

    public TunnelGoal(Mob mob) {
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
        if (target == null || !target.isAlive() || !mob.getMainHandItem().is(ItemTags.PICKAXES) || mob.getY() >= CEILING || mob.distanceToSqr(target) > RANGE * RANGE
                || !EventHooks.canEntityGrief(mob.level(), mob)) {
            stuck = 0;
            lastPos = null;
            return false;
        }
        Vec3 now = mob.position();
        boolean still = lastPos != null && now.distanceToSqr(lastPos) < 0.09 && mob.distanceToSqr(target) > 4.0;
        lastPos = now;
        stuck = still ? stuck + 1 : 0;
        PathNavigation navigation = mob.getNavigation();
        Path path = navigation.getPath();
        boolean unreachable = path == null || !path.canReach() || navigation.isStuck();
        if (!unreachable && stuck < 2) {
            return false;
        }
        block = pick(target);
        return block != null;
    }

    private BlockPos pick(LivingEntity target) {
        BlockPos base = mob.blockPosition();
        double dx = target.getX() - mob.getX();
        double dz = target.getZ() - mob.getZ();
        double dy = target.getY() - mob.getY();
        List<BlockPos> order = new ArrayList<>();
        if (dx * dx + dz * dz < 0.8) {
            if (dy > 1.0) {
                order.add(base.above(2));
            } else if (dy < -1.0) {
                order.add(base.below());
            }
        } else {
            BlockPos front = base.relative(Direction.getNearest(dx, 0.0, dz));
            if (dy > 1.0) {
                order.add(base.above(2));
                order.add(front.above(2));
                order.add(front.above());
            } else if (dy < -1.0) {
                order.add(front.above());
                order.add(front);
                order.add(front.below());
            } else {
                order.add(front);
                order.add(front.above());
            }
        }
        for (BlockPos pos : order) {
            BlockState state = mob.level().getBlockState(pos);
            if (state.getCollisionShape(mob.level(), pos).isEmpty()) {
                continue;
            }
            return diggable(pos) ? pos : null;
        }
        return null;
    }

    private boolean diggable(BlockPos pos) {
        Level level = mob.level();
        if (pos.getY() >= CEILING || level.getBlockEntity(pos) != null) {
            return false;
        }
        BlockState state = level.getBlockState(pos);
        float hardness = state.getDestroySpeed(level, pos);
        return !state.isAir() && hardness >= 0.0F && hardness <= MAX_HARDNESS && state.getFluidState().isEmpty()
                && !state.getCollisionShape(level, pos).isEmpty();
    }

    @Override
    public void start() {
        progress = 0;
        lastStage = -1;
        Level level = mob.level();
        BlockState state = level.getBlockState(block);
        float speed = Math.max(1.0F, mob.getMainHandItem().getDestroySpeed(state));
        needed = Math.max(20, Math.min(400, (int) (state.getDestroySpeed(level, block) * SLOWNESS / speed)));
        mob.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        return block != null && progress < needed && mob.getTarget() != null && mob.getY() < CEILING && diggable(block)
                && mob.distanceToSqr(Vec3.atCenterOf(block)) < 3.0 * 3.0;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        Level level = mob.level();
        mob.getLookControl().setLookAt(Vec3.atCenterOf(block));
        progress++;
        if (progress % 6 == 0) {
            mob.swing(InteractionHand.MAIN_HAND);
            SoundType sound = level.getBlockState(block).getSoundType(level, block, mob);
            level.playSound(null, block, sound.getHitSound(), mob.getSoundSource(), sound.getVolume() * 0.6F, sound.getPitch() * 0.8F);
        }
        int stage = (int) (progress / (float) needed * 10.0F);
        if (stage != lastStage) {
            level.destroyBlockProgress(mob.getId(), block, stage);
            lastStage = stage;
        }
        if (progress >= needed) {
            level.destroyBlock(block, false, mob);
            stuck = 0;
            lastPos = null;
            scanDelay = 0;
        }
    }

    @Override
    public void stop() {
        if (block != null) {
            mob.level().destroyBlockProgress(mob.getId(), block, -1);
        }
        block = null;
        LivingEntity target = mob.getTarget();
        if (target != null) {
            mob.getNavigation().moveTo(target, 1.0);
        }
    }
}
