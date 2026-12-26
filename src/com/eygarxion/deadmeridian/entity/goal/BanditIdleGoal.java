package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.Comparator;
import java.util.EnumSet;

public class BanditIdleGoal extends Goal {
    private final Bandit bandit;
    private Bandit partner;
    private int ticks;
    private boolean sitting;

    public BanditIdleGoal(Bandit bandit) {
        this.bandit = bandit;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (bandit.getTarget() != null || !bandit.getNavigation().isDone() || bandit.getRandom().nextInt(60) != 0) {
            return false;
        }
        partner = bandit.squadmates(5.0).stream().min(Comparator.comparingDouble(bandit::distanceToSqr)).orElse(null);
        sitting = partner == null || bandit.getRandom().nextFloat() < 0.35F;
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        if (--ticks <= 0 || bandit.getTarget() != null || bandit.hurtTime > 0) {
            return false;
        }
        Bandit leader = bandit.leader();
        if (leader != null && bandit.distanceToSqr(leader) > 64.0) {
            return false;
        }
        return sitting || partner != null && partner.isAlive() && bandit.distanceToSqr(partner) < 36.0;
    }

    @Override
    public void start() {
        bandit.getNavigation().stop();
        if (sitting) {
            ticks = 120 + bandit.getRandom().nextInt(240);
            bandit.setSitting(true);
        } else {
            ticks = 80 + bandit.getRandom().nextInt(160);
        }
    }

    @Override
    public void tick() {
        if (partner != null && !sitting) {
            bandit.getLookControl().setLookAt(partner, 30.0F, 30.0F);
        } else if (bandit.getRandom().nextInt(40) == 0) {
            bandit.setYHeadRot(bandit.getYHeadRot() + (bandit.getRandom().nextFloat() - 0.5F) * 90.0F);
        }
    }

    @Override
    public void stop() {
        bandit.setSitting(false);
        partner = null;
    }
}
