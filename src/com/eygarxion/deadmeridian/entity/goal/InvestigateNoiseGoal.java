package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.world.Noise;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import java.util.EnumSet;


public class InvestigateNoiseGoal extends Goal {
    private final PathfinderMob mob;
    private final double speed;
    private Vec3 spot;
    private int timeout;

    public InvestigateNoiseGoal(PathfinderMob mob, double speed) {
        this.mob = mob;
        this.speed = speed;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (mob.getTarget() != null) {
            return false;
        }
        spot = Noise.peek(mob);
        if (spot != null && wet(spot)) {
            Noise.forget(mob);
            spot = null;
        }
        return spot != null;
    }

    @Override
    public void start() {
        Noise.forget(mob);
        timeout = 400;
        mob.getNavigation().moveTo(spot.x, spot.y, spot.z, speed);
    }

    @Override
    public boolean canContinueToUse() {
        return mob.getTarget() == null && timeout > 0 && !mob.getNavigation().isDone();
    }

    @Override
    public void tick() {
        timeout--;
        Vec3 fresh = Noise.peek(mob);
        if (fresh != null) {
            Noise.forget(mob);
            if (wet(fresh)) {
                return;
            }
            spot = fresh;
            mob.getNavigation().moveTo(spot.x, spot.y, spot.z, speed);
        }
    }

    private boolean wet(Vec3 at) {
        BlockPos pos = BlockPos.containing(at);
        return !mob.level().getFluidState(pos).isEmpty() || !mob.level().getFluidState(pos.below()).isEmpty();
    }

    @Override
    public void stop() {
        spot = null;
    }
}
