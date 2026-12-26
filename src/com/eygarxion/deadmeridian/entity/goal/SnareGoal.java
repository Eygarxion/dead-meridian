package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Snare;
import com.eygarxion.deadmeridian.entity.projectile.SnareGlob;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class SnareGoal extends Goal {
    private static final double SHOOT_MIN = 6.0;
    private static final double SHOOT_MAX = 22.0;
    private static final double TOO_CLOSE = 5.0;
    private static final float SPEED = 1.6F;

    private final Snare snare;
    private LivingEntity target;
    private BlockPos perch;
    private int cooldown;
    private int stateTicks;
    private int perchTicks;
    private int fleeTicks;
    private int seen;

    public SnareGoal(Snare snare) {
        this.snare = snare;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        target = snare.getTarget();
        return target != null && target.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() || snare.getState() != Snare.STATE_IDLE;
    }

    @Override
    public void start() {
        cooldown = 30;
        perch = null;
        fleeTicks = 0;
        seen = 0;
        snare.setAggressive(true);
    }

    @Override
    public void stop() {
        if (snare.getState() == Snare.STATE_AIM) {
            snare.setState(Snare.STATE_IDLE);
        }
        snare.setAggressive(false);
        snare.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        byte state = snare.getState();
        if (target != null) {
            snare.getLookControl().setLookAt(target, 40.0F, 40.0F);
        }
        if (state == Snare.STATE_PULL) {
            snare.getNavigation().stop();
            stateTicks = 0;
            fleeTicks = 60;
            perch = null;
            cooldown = 90 + snare.getRandom().nextInt(50);
            return;
        }
        if (state == Snare.STATE_AIM) {
            snare.getNavigation().stop();
            if (++stateTicks >= Snare.AIM_TICKS) {
                if (target != null && target.isAlive() && snare.getSensing().hasLineOfSight(target)) {
                    shoot(target);
                    cooldown = 60 + snare.getRandom().nextInt(30);
                } else {
                    cooldown = 20;
                }
                snare.setState(Snare.STATE_IDLE);
            }
            return;
        }
        if (target == null) {
            return;
        }
        if (cooldown > 0) {
            cooldown--;
        }
        double distance = snare.distanceTo(target);
        boolean sees = snare.getSensing().hasLineOfSight(target);
        seen = sees ? seen + 1 : 0;
        if (fleeTicks > 0 || distance < TOO_CLOSE) {
            fleeTicks = Math.max(0, fleeTicks - 1);
            if (perch == null || snare.getNavigation().isDone()) {
                perch = findPerch(true);
                move();
            }
            return;
        }
        boolean high = snare.getY() >= target.getY() + 2.0 || perch != null && snare.blockPosition().distManhattan(perch) <= 2;
        if (cooldown == 0 && sees && seen > 6 && distance >= SHOOT_MIN && distance <= SHOOT_MAX && (high || ++perchTicks > 120)) {
            perchTicks = 0;
            snare.getNavigation().stop();
            snare.setState(Snare.STATE_AIM);
            stateTicks = 0;
            snare.playSound(ModSounds.SNARE_CHARGE.get(), 1.2F, 0.95F + snare.getRandom().nextFloat() * 0.1F);
            return;
        }
        if (perch == null || snare.getNavigation().isDone() && snare.blockPosition().distManhattan(perch) > 2 || snare.tickCount % 80 == 0 && !high) {
            perch = findPerch(false);
            move();
        }
    }

    private void move() {
        if (perch != null) {
            snare.getNavigation().moveTo(perch.getX() + 0.5, perch.getY(), perch.getZ() + 0.5, 1.15);
        } else if (target != null) {
            Vec3 away = LandRandomPos.getPosAway(snare, 12, 6, target.position());
            if (away != null) {
                snare.getNavigation().moveTo(away.x, away.y, away.z, 1.2);
            }
        }
    }

    private BlockPos findPerch(boolean escaping) {
        Level level = snare.level();
        BlockPos best = null;
        double bestScore = -1.0E9;
        for (int i = 0; i < 40; i++) {
            BlockPos guess = snare.blockPosition().offset(snare.getRandom().nextInt(25) - 12, 0, snare.getRandom().nextInt(25) - 12);
            BlockPos top = surface(level, guess);
            if (top == null) {
                continue;
            }
            double distance = Math.sqrt(top.distToCenterSqr(target.position()));
            if (distance < (escaping ? 10.0 : 7.0) || distance > SHOOT_MAX - 2.0) {
                continue;
            }
            double height = top.getY() - target.getY();
            double score = height * 3.0 - Math.abs(distance - 13.0) - Math.sqrt(top.distSqr(snare.blockPosition())) * 0.2;
            if (score > bestScore) {
                bestScore = score;
                best = top;
            }
        }
        return best;
    }

    private BlockPos surface(Level level, BlockPos column) {
        BlockPos.MutableBlockPos cursor = column.mutable().setY(Math.min(level.getMaxBuildHeight() - 2, column.getY() + 14));
        for (int i = 0; i < 28; i++) {
            BlockPos below = cursor.below();
            if (level.getBlockState(cursor).isAir() && level.getBlockState(cursor.above()).isAir()
                    && level.getBlockState(below).isFaceSturdy(level, below, Direction.UP) && level.getFluidState(below).isEmpty()) {
                return cursor.immutable();
            }
            cursor.move(Direction.DOWN);
        }
        return null;
    }

    private void shoot(LivingEntity target) {
        SnareGlob glob = new SnareGlob(snare.level(), snare);
        Vec3 mouth = snare.getEyePosition().subtract(0.0, 0.3, 0.0);
        glob.setPos(mouth.x, mouth.y, mouth.z);
        Vec3 aim = target.position().add(0.0, target.getBbHeight() * 0.55, 0.0);
        double time = aim.subtract(mouth).horizontalDistance() / SPEED;
        aim = aim.add(target.getDeltaMovement().multiply(1.0, 0.0, 1.0).scale(time * 0.7));
        double dx = aim.x - mouth.x;
        double dz = aim.z - mouth.z;
        double flat = Math.sqrt(dx * dx + dz * dz);
        time = Math.max(1.0, flat / SPEED);
        double dy = aim.y - mouth.y + 0.5 * SnareGlob.GRAVITY * time * time;
        glob.shoot(dx, dy, dz, (float) (Math.sqrt(flat * flat + dy * dy) / time), 1.0F);
        snare.level().addFreshEntity(glob);
        snare.playSound(ModSounds.SNARE_SPIT.get(), 1.3F, 0.9F + snare.getRandom().nextFloat() * 0.2F);
    }
}
