package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;


public class BanditMeleeGoal extends MeleeAttackGoal {
    private final Bandit bandit;

    public BanditMeleeGoal(Bandit bandit) {
        super(bandit, 1.15, true);
        this.bandit = bandit;
    }

    @Override
    public boolean canUse() {
        return !bandit.armed() && super.canUse();
    }

    @Override
    public boolean canContinueToUse() {
        return !bandit.armed() && super.canContinueToUse();
    }

    @Override
    public void start() {
        super.start();
        bandit.setSitting(false);
        bandit.setTalking(false);
    }
}
