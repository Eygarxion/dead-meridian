package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Prowler;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.world.Chunks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class ProwlerHuntGoal extends Goal {
    private static final double ORBIT_RADIUS = 9.0;
    private static final double SHY_RADIUS = 14.0;
    private static final double MAX_LEAP = 12.0;
    private static final int PERCH_SEARCH = 11;
    private static final int AMBUSH_PATIENCE = 120;
    private static final int APPROACH_TIMEOUT = 200;
    private static final double CLIMB_SPEED = 0.24;

    private enum Step { STALK, APPROACH, SCALE, MOUNT }

    private final Prowler prowler;
    private LivingEntity target;
    private Step step = Step.STALK;
    private BlockPos perch;
    private BlockPos base;
    private int stalkTicks;
    private int phaseTicks;
    private int orbitSign = 1;
    private double leapStartY;
    private Vec3 lastTargetPos;
    private Vec3 targetVelocity = Vec3.ZERO;
    private Vec3 lastLeapPos;
    private int ambushTicks;

    public ProwlerHuntGoal(Prowler prowler) {
        this.prowler = prowler;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        LivingEntity candidate = prowler.getTarget();
        return candidate != null && candidate.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        if (prowler.getPhase() == Prowler.PHASE_LEAP || prowler.isScaling()) {
            return true;
        }
        LivingEntity current = prowler.getTarget();
        return current != null && current.isAlive() && prowler.distanceToSqr(current) < 48.0 * 48.0;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        target = prowler.getTarget();
        prowler.setAggressive(true);
        orbitSign = prowler.getRandom().nextBoolean() ? 1 : -1;
        enterStalk(0);
    }

    @Override
    public void stop() {
        prowler.setAggressive(false);
        prowler.setScaling(false);
        prowler.setWatched(false);
        prowler.setPhase(Prowler.PHASE_IDLE);
        prowler.getNavigation().stop();
        perch = null;
        base = null;
        step = Step.STALK;
    }

    @Override
    public void tick() {
        LivingEntity current = prowler.getTarget();
        if (current != null) {
            target = current;
        }
        if (target == null) {
            return;
        }
        trackTarget();
        phaseTicks++;
        switch (prowler.getPhase()) {
            case Prowler.PHASE_CROUCH -> tickCrouch();
            case Prowler.PHASE_LEAP -> tickLeap();
            case Prowler.PHASE_RECOVER -> tickRecover();
            default -> {
                switch (step) {
                    case APPROACH -> tickApproach();
                    case SCALE -> tickScale();
                    case MOUNT -> tickMount();
                    default -> tickStalk();
                }
            }
        }
    }

    private void trackTarget() {
        Vec3 now = target.position();
        if (lastTargetPos != null) {
            Vec3 step = now.subtract(lastTargetPos);
            if (step.lengthSqr() > 4.0) {
                step = Vec3.ZERO;
            }
            targetVelocity = targetVelocity.scale(0.55).add(step.scale(0.45));
        }
        lastTargetPos = now;
    }

    private void enterStalk(int ticks) {
        prowler.setScaling(false);
        prowler.setPhase(Prowler.PHASE_STALK);
        step = Step.STALK;
        stalkTicks = ticks;
        phaseTicks = 0;
        perch = null;
        base = null;
    }

    private boolean isBeingWatched() {
        if (!(target instanceof Player player) || prowler.distanceToSqr(player) > 24.0 * 24.0) {
            return false;
        }
        Vec3 look = player.getViewVector(1.0F).normalize();
        Vec3 toward = prowler.getEyePosition().subtract(player.getEyePosition()).normalize();
        return look.dot(toward) > 0.965 && player.hasLineOfSight(prowler);
    }

    private void tickStalk() {
        stalkTicks++;
        boolean watched = isBeingWatched();
        prowler.setWatched(watched);
        if (!watched) {
            prowler.getLookControl().setLookAt(target, 30.0F, 30.0F);
        }
        if (stalkTicks > 4 && phaseTicks % 20 == 0 && tryPlanClimb()) {
            prowler.setWatched(false);
            return;
        }
        double distance = prowler.distanceTo(target);
        if (phaseTicks % 10 == 1 || watched && phaseTicks % 5 == 0) {
            boolean tooClose = distance < 5.0;
            double radius = watched ? SHY_RADIUS : tooClose ? ORBIT_RADIUS + 3.0 : ORBIT_RADIUS;
            double angle = Math.atan2(prowler.getZ() - target.getZ(), prowler.getX() - target.getX()) + orbitSign * (watched ? 1.0 : 0.6);
            double x = target.getX() + Math.cos(angle) * radius;
            double z = target.getZ() + Math.sin(angle) * radius;
            prowler.getNavigation().moveTo(x, target.getY(), z, watched || tooClose ? 1.35 : 1.05);
            if (prowler.getRandom().nextInt(14) == 0) {
                orbitSign = -orbitSign;
            }
        }
        if (!watched && stalkTicks > 90 && distance > 3.0 && distance < 10.0 && prowler.onGround() && prowler.getSensing().hasLineOfSight(target)) {
            enterCrouch(12);
        }
    }

    private boolean tryPlanClimb() {
        BlockPos found = findPerch();
        if (found == null) {
            return false;
        }
        BlockPos side = approachColumn(found);
        if (side == null) {
            return false;
        }
        BlockPos ground = groundBelow(side, found.getY());
        if (ground == null) {
            return false;
        }
        perch = found;
        base = ground;
        step = Step.APPROACH;
        phaseTicks = 0;
        prowler.getNavigation().moveTo(base.getX() + 0.5, base.getY(), base.getZ() + 0.5, 1.3);
        return true;
    }

    private void tickApproach() {
        prowler.getLookControl().setLookAt(Vec3.atCenterOf(perch));
        double flat = horizontalDistance(prowler.position(), Vec3.atBottomCenterOf(base));
        if (flat < 0.75 && Math.abs(prowler.getY() - base.getY()) < 1.6) {
            prowler.getNavigation().stop();
            prowler.setScaling(true);
            step = Step.SCALE;
            phaseTicks = 0;
            return;
        }
        if (phaseTicks > APPROACH_TIMEOUT) {
            enterStalk(120);
            return;
        }
        if (phaseTicks % 10 == 0) {
            if (!canSee(Vec3.atBottomCenterOf(perch).add(0.0, 1.5, 0.0), target) && !tryPlanClimb()) {
                enterStalk(120);
                return;
            }
            prowler.getNavigation().moveTo(base.getX() + 0.5, base.getY(), base.getZ() + 0.5, 1.3);
        }
    }

    private void tickScale() {
        Vec3 column = Vec3.atBottomCenterOf(base);
        faceToward(Vec3.atBottomCenterOf(perch));
        prowler.setPos(column.x, prowler.getY(), column.z);
        prowler.setDeltaMovement(0.0, CLIMB_SPEED, 0.0);
        if (prowler.getY() >= perch.getY() + 0.05) {
            prowler.setDeltaMovement(Vec3.ZERO);
            step = Step.MOUNT;
            phaseTicks = 0;
        } else if (phaseTicks > 200) {
            prowler.setScaling(false);
            enterStalk(120);
        }
    }

    private void tickMount() {
        Vec3 spot = Vec3.atBottomCenterOf(perch);
        Vec3 offset = spot.subtract(prowler.position());
        if (offset.horizontalDistance() < 0.2 || phaseTicks > 20) {
            prowler.setPos(spot.x, spot.y, spot.z);
            prowler.setDeltaMovement(Vec3.ZERO);
            prowler.setScaling(false);
            step = Step.STALK;
            enterCrouch(20 + prowler.getRandom().nextInt(16));
            return;
        }
        Vec3 move = new Vec3(offset.x, Math.max(0.0, offset.y), offset.z).normalize().scale(0.2);
        prowler.setDeltaMovement(move);
    }

    private void enterCrouch(int ticks) {
        ambushTicks = 0;
        prowler.setWatched(false);
        prowler.setPhase(Prowler.PHASE_CROUCH);
        prowler.getNavigation().stop();
        phaseTicks = -ticks;
    }

    private void tickCrouch() {
        prowler.getNavigation().stop();
        prowler.getLookControl().setLookAt(target, 60.0F, 60.0F);
        faceToward(target.position());
        prowler.setDeltaMovement(0.0, prowler.getDeltaMovement().y, 0.0);
        if (phaseTicks < 0) {
            return;
        }
        double horizontal = horizontalDistance(prowler.position(), target.position());
        boolean perched = prowler.getY() - target.getY() > 2.0;
        if (horizontal <= MAX_LEAP && horizontal > 1.0 && prowler.getSensing().hasLineOfSight(target)
                && arcClear(prowler.position(), predictLanding(prowler.position()))) {
            leap();
        } else if (perched && ambushTicks++ < AMBUSH_PATIENCE && horizontal < MAX_LEAP * 2.0) {
            prowler.setWatched(isBeingWatched());
        } else {
            enterStalk(60);
        }
    }

    private int flightTicks(Vec3 start, Vec3 aim) {
        return Mth.clamp((int) Math.round(horizontalDistance(start, aim)) + 3, 5, 18);
    }

    private Vec3 predictLanding(Vec3 start) {
        Vec3 drift = new Vec3(targetVelocity.x, 0.0, targetVelocity.z);
        Vec3 aim = target.position();
        for (int i = 0; i < 4; i++) {
            aim = target.position().add(drift.scale(flightTicks(start, aim) * 0.85));
        }
        return aim.add(0.0, 0.25, 0.0);
    }

    private boolean arcClear(Vec3 start, Vec3 aim) {
        int flight = flightTicks(start, aim);
        Vec3 velocity = launchVelocity(start, aim, flight);
        Vec3 pos = start.add(0.0, prowler.getBbHeight() * 0.5, 0.0);
        double vx = velocity.x;
        double vy = velocity.y;
        double vz = velocity.z;
        for (int t = 0; t < flight - 2; t++) {
            Vec3 next = pos.add(vx, vy, vz);
            if (prowler.level().clip(new ClipContext(pos, next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, prowler))
                    .getType() != HitResult.Type.MISS) {
                return false;
            }
            pos = next;
            vy = (vy - 0.08) * 0.98;
            vx *= 0.91;
            vz *= 0.91;
        }
        return true;
    }

    private static Vec3 launchVelocity(Vec3 start, Vec3 aim, int flight) {
        double dx = aim.x - start.x;
        double dz = aim.z - start.z;
        double flat = Math.sqrt(dx * dx + dz * dz);
        double horizontalSpeed = flat * (1.0 - 0.91) / (1.0 - Math.pow(0.91, flight));
        double vx = flat < 1.0E-4 ? 0.0 : dx / flat * horizontalSpeed;
        double vz = flat < 1.0E-4 ? 0.0 : dz / flat * horizontalSpeed;
        return new Vec3(vx, solveVertical(aim.y - start.y, flight), vz);
    }

    private void leap() {
        Vec3 start = prowler.position();
        Vec3 aim = predictLanding(start);
        Vec3 velocity = launchVelocity(start, aim, flightTicks(start, aim));
        leapStartY = start.y;
        lastLeapPos = start;
        prowler.getNavigation().stop();
        prowler.setOnGround(false);
        prowler.setDeltaMovement(velocity);
        prowler.hasImpulse = true;
        faceToward(aim);
        prowler.setPhase(Prowler.PHASE_LEAP);
        phaseTicks = 0;
        prowler.playSound(ModSounds.PROWLER_POUNCE.get(), 3.5F, 0.9F + prowler.getRandom().nextFloat() * 0.2F);
    }

    private static double solveVertical(double rise, int ticks) {
        double low = -1.5;
        double high = 3.0;
        for (int i = 0; i < 40; i++) {
            double mid = (low + high) * 0.5;
            double y = 0.0;
            double v = mid;
            for (int t = 0; t < ticks; t++) {
                y += v;
                v = (v - 0.08) * 0.98;
            }
            if (y < rise) {
                low = mid;
            } else {
                high = mid;
            }
        }
        return (low + high) * 0.5;
    }

    private void tickLeap() {
        prowler.setZza(0.0F);
        prowler.setXxa(0.0F);
        Vec3 lift = new Vec3(0.0, prowler.getBbHeight() * 0.5, 0.0);
        Vec3 from = (lastLeapPos == null ? prowler.position() : lastLeapPos).add(lift);
        Vec3 to = prowler.position().add(lift);
        lastLeapPos = prowler.position();
        AABB reach = target.getBoundingBox().inflate(prowler.getBbWidth() * 0.5 + 0.3, prowler.getBbHeight() * 0.5, prowler.getBbWidth() * 0.5 + 0.3);
        if (reach.contains(to) || reach.clip(from, to).isPresent()) {
            strike();
            return;
        }
        steer();
        if ((prowler.onGround() || prowler.isInWater()) && phaseTicks > 3 || phaseTicks > 70) {
            miss();
        }
    }

    private void steer() {
        Vec3 motion = prowler.getDeltaMovement();
        double speed = motion.horizontalDistance();
        Vec3 want = target.position().add(targetVelocity.scale(2.0)).subtract(prowler.position());
        if (speed < 0.05 || want.horizontalDistanceSqr() < 0.25 || motion.x * want.x + motion.z * want.z <= 0.0) {
            return;
        }
        double current = Math.atan2(motion.z, motion.x);
        double desired = Math.atan2(want.z, want.x);
        double turn = Mth.clamp(Mth.wrapDegrees((desired - current) * Mth.RAD_TO_DEG), -9.0, 9.0) * Mth.DEG_TO_RAD;
        double angle = current + turn;
        prowler.setDeltaMovement(Math.cos(angle) * speed, motion.y, Math.sin(angle) * speed);
    }

    private void strike() {
        double height = Math.max(0.0, leapStartY - target.getY());
        float damage = (float) Math.min(12.0, 4.0 + height);
        target.hurt(prowler.damageSources().mobAttack(prowler), damage);
        Vec3 push = target.position().subtract(prowler.position()).multiply(1.0, 0.0, 1.0).normalize();
        target.knockback(0.6, -push.x, -push.z);
        prowler.setDeltaMovement(push.x * -0.35, 0.3, push.z * -0.35);
        prowler.fallDistance = 0.0F;
        enterRecover(30);
    }

    private void miss() {
        double drop = leapStartY - prowler.getY();
        if (drop > 3.0) {
            prowler.hurt(prowler.damageSources().fall(), (float) ((drop - 3.0) * 1.5 + 1.0));
        }
        if (prowler.isAlive()) {
            enterRecover(drop > 3.0 ? 50 : 30);
        }
    }

    private void enterRecover(int ticks) {
        prowler.setPhase(Prowler.PHASE_RECOVER);
        phaseTicks = -ticks;
        Vec3 away = prowler.position().subtract(target.position()).multiply(1.0, 0.0, 1.0);
        if (away.lengthSqr() < 1.0E-4) {
            away = new Vec3(1.0, 0.0, 0.0);
        }
        Vec3 spot = prowler.position().add(away.normalize().scale(8.0));
        prowler.getNavigation().moveTo(spot.x, spot.y, spot.z, 1.35);
    }

    private void tickRecover() {
        if (phaseTicks >= 0) {
            enterStalk(20);
        }
    }

    private BlockPos findPerch() {
        Level level = prowler.level();
        BlockPos best = null;
        double bestScore = Double.NEGATIVE_INFINITY;
        int tx = target.getBlockX();
        int ty = target.getBlockY();
        int tz = target.getBlockZ();
        for (int dx = -PERCH_SEARCH; dx <= PERCH_SEARCH; dx++) {
            for (int dz = -PERCH_SEARCH; dz <= PERCH_SEARCH; dz++) {
                double radius = Math.sqrt(dx * dx + dz * dz);
                if (radius < 2.5 || radius > PERCH_SEARCH) {
                    continue;
                }
                for (int y = ty + 9; y >= ty + 3; y--) {
                    BlockPos feet = new BlockPos(tx + dx, y, tz + dz);
                    if (!isStandable(level, feet)) {
                        continue;
                    }
                    double fromProwler = prowler.position().distanceTo(Vec3.atBottomCenterOf(feet));
                    double rise = y - target.getY();
                    double score = Math.min(rise, 6.0) * 1.5 - Math.max(0.0, rise - 6.0) - Math.abs(radius - 6.5) * 0.8 - fromProwler * 0.15
                            + wallBelow(level, feet) * 0.4;
                    Vec3 spot = Vec3.atBottomCenterOf(feet);
                    if (fromProwler < 28.0 && score > bestScore && canSee(spot.add(0.0, 1.5, 0.0), target)
                            && arcClear(spot, target.position().add(0.0, 0.25, 0.0))) {
                        bestScore = score;
                        best = feet;
                    }
                    break;
                }
            }
        }
        return best;
    }

    private static int wallBelow(Level level, BlockPos feet) {
        int height = 0;
        BlockPos.MutableBlockPos pos = feet.below().mutable();
        while (height < 12 && !isOpen(level, pos)) {
            height++;
            pos.move(0, -1, 0);
        }
        return height;
    }

    private BlockPos approachColumn(BlockPos feet) {
        Level level = prowler.level();
        BlockPos best = null;
        double bestDistance = Double.MAX_VALUE;
        for (Direction direction : Direction.Plane.HORIZONTAL) {
            BlockPos side = feet.relative(direction);
            if (!isOpen(level, side) || !isOpen(level, side.above())) {
                continue;
            }
            double distance = prowler.distanceToSqr(Vec3.atCenterOf(side));
            if (distance < bestDistance) {
                bestDistance = distance;
                best = side;
            }
        }
        return best;
    }

    private BlockPos groundBelow(BlockPos column, int fromY) {
        Level level = prowler.level();
        BlockPos.MutableBlockPos pos = column.mutable();
        for (int i = 0; i < 24; i++) {
            pos.setY(fromY - i);
            BlockPos below = pos.below();
            if (level.getBlockState(below).isFaceSturdy(level, below, Direction.UP) && isOpen(level, pos) && isOpen(level, pos.above())) {
                return pos.immutable();
            }
        }
        return null;
    }

    private static boolean isOpen(Level level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty() && level.getFluidState(pos).isEmpty();
    }

    private static boolean isStandable(Level level, BlockPos feet) {
        BlockPos below = feet.below();
        return Chunks.ready(level, feet)
                && level.getBlockState(below).isFaceSturdy(level, below, Direction.UP)
                && isOpen(level, feet)
                && isOpen(level, feet.above());
    }

    private boolean canSee(Vec3 from, LivingEntity entity) {
        return prowler.level().clip(new ClipContext(from, entity.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, prowler))
                .getType() == HitResult.Type.MISS;
    }

    private void faceToward(Vec3 point) {
        float yaw = (float) (Mth.atan2(point.z - prowler.getZ(), point.x - prowler.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        prowler.setYRot(yaw);
        prowler.setYBodyRot(yaw);
        prowler.setYHeadRot(yaw);
    }

    private static double horizontalDistance(Vec3 a, Vec3 b) {
        return Math.sqrt(Mth.square(a.x - b.x) + Mth.square(a.z - b.z));
    }
}
