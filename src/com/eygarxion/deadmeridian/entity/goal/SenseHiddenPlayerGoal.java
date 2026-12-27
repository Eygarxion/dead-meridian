package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.world.Disguise;
import com.eygarxion.deadmeridian.world.Stealth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;

import java.util.EnumSet;

public class SenseHiddenPlayerGoal extends Goal {
    private static final double RANGE = 18.0;
    private static final double SNEAK_RANGE = 8.0;

    private final Mob mob;
    private Player found;
    private int scanDelay;

    public SenseHiddenPlayerGoal(Mob mob) {
        this.mob = mob;
        setFlags(EnumSet.of(Flag.TARGET));
    }

    @Override
    public boolean canUse() {
        if (mob.getTarget() != null || --scanDelay > 0) {
            return false;
        }
        scanDelay = 20 + mob.getRandom().nextInt(10);
        found = null;
        double best = Double.MAX_VALUE;
        for (Player player : mob.level().getEntitiesOfClass(Player.class, mob.getBoundingBox().inflate(RANGE))) {
            if (!player.isAlive() || player.isCreative() || player.isSpectator() || Disguise.fools(mob, player)) {
                continue;
            }
            double reach = (Stealth.low(player) ? SNEAK_RANGE : RANGE) * Disguise.sight(player);
            double distance = mob.distanceToSqr(player);
            if (distance < reach * reach && distance < best) {
                best = distance;
                found = player;
            }
        }
        return found != null;
    }

    @Override
    public void start() {
        mob.setTarget(found);
    }

    @Override
    public boolean canContinueToUse() {
        return found != null && mob.getTarget() == found && found.isAlive() && !found.isCreative() && !found.isSpectator()
                && mob.distanceToSqr(found) < (RANGE + 8.0) * (RANGE + 8.0);
    }

    @Override
    public void stop() {
        if (found != null && mob.getTarget() == found) {
            mob.setTarget(null);
        }
        found = null;
    }
}
