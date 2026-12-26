package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class BanditPatrolGoal extends Goal {
    private static final double LEASH = 28.0;

    private final Bandit bandit;
    private int cooldown;

    public BanditPatrolGoal(Bandit bandit) {
        this.bandit = bandit;
        this.cooldown = 100 + bandit.getRandom().nextInt(200);
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (!bandit.isLeader() || bandit.getTarget() != null || --cooldown > 0) {
            return false;
        }
        Vec3 home = Vec3.atBottomCenterOf(bandit.home());
        Vec3 spot = bandit.position().distanceTo(home) > LEASH ? LandRandomPos.getPosTowards(bandit, 16, 6, home)
                : LandRandomPos.getPos(bandit, 14, 6);
        if (spot == null) {
            cooldown = 60;
            return false;
        }
        bandit.getNavigation().moveTo(spot.x, spot.y, spot.z, 0.75);
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return bandit.getTarget() == null && !bandit.getNavigation().isDone();
    }

    @Override
    public void start() {
        bandit.setSitting(false);
        bandit.setTalking(false);
    }

    @Override
    public void stop() {
        cooldown = 240 + bandit.getRandom().nextInt(360);
    }
}
