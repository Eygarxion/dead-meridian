package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Soldier;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class SoldierPatrolGoal extends Goal {
    private final Soldier soldier;
    private int wait;
    private int stuck;
    private Vec3 goal;

    public SoldierPatrolGoal(Soldier soldier) {
        this.soldier = soldier;
        this.wait = 40 + soldier.getRandom().nextInt(80);
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (!soldier.isLeader() || soldier.sentry() || soldier.getTarget() != null) {
            return false;
        }
        if (wait > 0) {
            wait--;
            return false;
        }
        goal = pick();
        return goal != null;
    }

    private Vec3 pick() {
        if (soldier.guard()) {
            BlockPos post = soldier.post();
            Vec3 center = Vec3.atBottomCenterOf(post);
            int reach = Math.max(6, soldier.postRadius() - 4);
            if (soldier.position().distanceTo(center) > reach) {
                return LandRandomPos.getPosTowards(soldier, 12, 4, center);
            }
            for (int attempt = 0; attempt < 6; attempt++) {
                Vec3 spot = LandRandomPos.getPos(soldier, 16, 4);
                if (spot != null && spot.distanceTo(center) < reach) {
                    return spot;
                }
            }
            return null;
        }
        BlockPos next = soldier.nextWaypoint(false);
        if (next == null) {
            return LandRandomPos.getPos(soldier, 14, 5);
        }
        if (soldier.blockPosition().distSqr(next) < 9.0) {
            next = soldier.nextWaypoint(true);
        }
        return Vec3.atBottomCenterOf(next);
    }

    @Override
    public void start() {
        stuck = 0;
        soldier.setSitting(false);
        soldier.setTalking(false);
        soldier.getNavigation().moveTo(goal.x, goal.y, goal.z, soldier.guard() ? 0.6 : 0.72);
    }

    @Override
    public boolean canContinueToUse() {
        return soldier.getTarget() == null && !soldier.getNavigation().isDone() && stuck < 400;
    }

    @Override
    public void tick() {
        stuck++;
    }

    @Override
    public void stop() {
        if (!soldier.guard() && soldier.nextWaypoint(false) != null && soldier.position().distanceToSqr(goal) < 16.0) {
            soldier.nextWaypoint(true);
        }
        wait = soldier.guard() ? 120 + soldier.getRandom().nextInt(200) : 30 + soldier.getRandom().nextInt(60);
    }
}
