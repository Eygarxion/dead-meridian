package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

public class BanditFollowLeaderGoal extends Goal {
    private final Bandit bandit;
    private Bandit leader;
    private int repath;

    public BanditFollowLeaderGoal(Bandit bandit) {
        this.bandit = bandit;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (bandit.getTarget() != null) {
            return false;
        }
        leader = bandit.leader();
        return leader != null && bandit.distanceToSqr(leader) > 36.0;
    }

    @Override
    public boolean canContinueToUse() {
        return bandit.getTarget() == null && leader != null && leader.isAlive() && bandit.distanceToSqr(leader) > 9.0;
    }

    @Override
    public void start() {
        repath = 0;
        bandit.setSitting(false);
        bandit.setTalking(false);
    }

    @Override
    public void tick() {
        bandit.getLookControl().setLookAt(leader, 20.0F, 20.0F);
        if (--repath <= 0) {
            repath = 10;
            bandit.getNavigation().moveTo(leader, bandit.distanceToSqr(leader) > 144.0 ? 1.15 : 0.9);
        }
    }

    @Override
    public void stop() {
        bandit.getNavigation().stop();
    }
}
