package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Survivor;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.targeting.TargetingConditions;
import net.minecraft.world.entity.player.Player;
import java.util.EnumSet;


public class SurvivorCaptiveGoal extends Goal {
    private final Survivor survivor;
    private LivingEntity watched;
    private int glance;

    public SurvivorCaptiveGoal(Survivor survivor) {
        this.survivor = survivor;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        return !survivor.free();
    }

    @Override
    public void start() {
        survivor.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        survivor.getNavigation().stop();
        if (--glance <= 0) {
            glance = 30 + survivor.getRandom().nextInt(50);
            Player player = survivor.level().getNearestPlayer(survivor, 10.0);
            watched = player != null && survivor.getRandom().nextBoolean() ? player
                    : survivor.level().getNearestEntity(Bandit.class, TargetingConditions.forNonCombat(),
                    survivor, survivor.getX(), survivor.getY(), survivor.getZ(), survivor.getBoundingBox().inflate(6.0));
        }
        if (watched != null && watched.isAlive()) {
            survivor.getLookControl().setLookAt(watched, 20.0F, 20.0F);
        }
    }
}
