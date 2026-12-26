package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.List;

public class PileUpGoal extends Goal {
    private static final double MIN_RISE = 1.6;
    private static final double REACH = 18.0;
    private static final int CROWD = 3;
    private static final double CLIMB_SPEED = 0.3;
    private static final double LAYER = 1.95;
    private static final int MAX_LAYERS = 5;
    private static final int PERCH_LIMIT = 200;
    private static final int PERCH_REST = 40;
    private static final String PERCH = "deadmeridian_perch";
    private static final String LOOSE = "deadmeridian_loose";
    private final Mob mob;
    private int checkDelay;
    private int idle;
    private int crowdDelay;
    private int crowdSize;

    public PileUpGoal(Mob mob) {
        this.mob = mob;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (--checkDelay > 0) {
            return false;
        }
        checkDelay = 10;
        LivingEntity target = mob.getTarget();
        if (target == null || target.getY() - mob.getY() < MIN_RISE || horizontal(target) > REACH) {
            return false;
        }
        if (!mob.horizontalCollision && !mob.getNavigation().isStuck() && !mob.getNavigation().isDone()) {
            return false;
        }
        return crowd().size() >= CROWD;
    }

    @Override
    public boolean canContinueToUse() {
        LivingEntity target = mob.getTarget();
        return target != null && target.isAlive() && idle < 60 && target.getY() - mob.getY() > 0.5 && horizontal(target) <= REACH + 4.0;
    }

    @Override
    public void start() {
        idle = 0;
        crowdDelay = 0;
        mob.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        LivingEntity target = mob.getTarget();
        if (target == null) {
            return;
        }
        mob.getLookControl().setLookAt(target, 30.0F, 30.0F);
        mob.getMoveControl().setWantedPosition(target.getX(), target.getY(), target.getZ(), 1.0);
        Mob lift = backToClimb();
        if (lift != null && !crowdAllows()) {
            lift = null;
        }
        if (lift != null && (mob.horizontalCollision || mob.distanceToSqr(lift) < 1.2)) {
            Vec3 motion = mob.getDeltaMovement();
            Vec3 push = target.position().subtract(mob.position()).multiply(1.0, 0.0, 1.0);
            push = push.lengthSqr() > 1.0E-4 ? push.normalize().scale(0.05) : Vec3.ZERO;
            mob.setDeltaMovement(motion.x + push.x, Math.max(motion.y, CLIMB_SPEED), motion.z + push.z);
            mob.fallDistance = 0.0F;
            idle = 0;
        } else {
            idle++;
        }
    }

    private Mob backToClimb() {
        double feet = mob.getY();
        Mob best = null;
        double bestTop = feet + 0.3;
        for (Mob other : mob.level().getEntitiesOfClass(Mob.class, mob.getBoundingBox().inflate(0.9, 0.2, 0.9),
                other -> other != mob && other.isAlive() && supports(other))) {
            if (mob.onGround() && Math.abs(other.getY() - feet) < 0.3 && other.getId() > mob.getId()) {
                continue;
            }
            double top = other.getBoundingBox().maxY;
            if (top > bestTop && top < feet + mob.getBbHeight() + 0.6) {
                bestTop = top;
                best = other;
            }
        }
        return best;
    }

    private boolean crowdAllows() {
        double base = base();
        int layer = (int) Math.floor((mob.getY() - base + 0.6) / LAYER) + 1;
        if (layer > MAX_LAYERS) {
            return false;
        }
        if (--crowdDelay <= 0) {
            crowdDelay = 10;
            AABB area = new AABB(mob.getX() - 4.0, base - 1.0, mob.getZ() - 4.0, mob.getX() + 4.0, mob.getY() + 3.0, mob.getZ() + 4.0);
            crowdSize = mob.level().getEntitiesOfClass(Mob.class, area, other -> other.isAlive() && other.getType().is(ModTags.CLIMBERS)).size();
        }
        return crowdSize >= (layer + 1) * (layer + 2) / 2;
    }

    private double base() {
        BlockPos.MutableBlockPos pos = mob.blockPosition().mutable();
        for (int i = 0; i < 16; i++) {
            pos.move(0, -1, 0);
            if (!mob.level().getBlockState(pos).getCollisionShape(mob.level(), pos).isEmpty()) {
                return pos.getY() + 1.0;
            }
        }
        return mob.getY() - 16.0;
    }

    private static boolean supports(Mob other) {
        return other.onGround() && !other.isPassenger() && other.getType().is(ModTags.CLIMBERS);
    }

    public static void release(Mob mob, int ticks) {
        mob.getPersistentData().putLong(LOOSE, mob.level().getGameTime() + ticks);
    }

    private List<Mob> crowd() {
        return mob.level().getEntitiesOfClass(Mob.class, new AABB(mob.blockPosition()).inflate(4.0, 3.0, 4.0),
                other -> other.isAlive() && other.getType().is(ModTags.ZOMBIES));
    }

    private double horizontal(LivingEntity target) {
        double dx = target.getX() - mob.getX();
        double dz = target.getZ() - mob.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    public static void settle(Mob mob) {
        CompoundTag data = mob.getPersistentData();
        int perch = data.getInt(PERCH);
        if (mob.onGround() || mob.isPassenger()) {
            if (perch != 0) {
                data.remove(PERCH);
            }
            return;
        }
        if (perch < 0) {
            data.putInt(PERCH, perch + 1);
            return;
        }
        if (mob.getDeltaMovement().y > 0.05 || data.contains(LOOSE) && loose(mob, data)) {
            return;
        }
        double feet = mob.getY();
        for (Mob other : mob.level().getEntitiesOfClass(Mob.class, mob.getBoundingBox().inflate(0.0, 0.7, 0.0).move(0.0, -0.5, 0.0),
                other -> other != mob && other.isAlive() && supports(other))) {
            double top = other.getBoundingBox().maxY;
            double dx = other.getX() - mob.getX();
            double dz = other.getZ() - mob.getZ();
            if (dx * dx + dz * dz < 0.5 && top <= feet + 0.35 && top >= feet - 0.7) {
                if (perch >= PERCH_LIMIT) {
                    data.putInt(PERCH, -PERCH_REST);
                    return;
                }
                data.putInt(PERCH, perch + 1);
                mob.setPos(mob.getX(), top, mob.getZ());
                Vec3 motion = mob.getDeltaMovement();
                mob.setDeltaMovement(motion.x, 0.0, motion.z);
                mob.setOnGround(true);
                mob.fallDistance = 0.0F;
                return;
            }
        }
    }

    private static boolean loose(Mob mob, CompoundTag data) {
        if (data.getLong(LOOSE) > mob.level().getGameTime()) {
            return true;
        }
        data.remove(LOOSE);
        return false;
    }
}
