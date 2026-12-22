package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Survivor;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import java.util.EnumSet;


public class SurvivorStayGoal extends Goal {
    private final Survivor survivor;

    public SurvivorStayGoal(Survivor survivor) {
        this.survivor = survivor;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        BlockPos post = survivor.post();
        return survivor.mode() == Survivor.Mode.STAY && post != null && survivor.getTarget() == null && survivor.free()
                && survivor.blockPosition().distSqr(post) > 4.0;
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() && !survivor.getNavigation().isDone();
    }

    @Override
    public void start() {
        BlockPos post = survivor.post();
        survivor.getNavigation().moveTo(post.getX() + 0.5, post.getY(), post.getZ() + 0.5, 0.9);
    }
}
