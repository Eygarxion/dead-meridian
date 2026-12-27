package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.world.BloodTrail;
import com.eygarxion.deadmeridian.world.Disguise;
import com.eygarxion.deadmeridian.world.Threat;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

public class FollowBloodGoal extends Goal {
    private static final double SCENT_RANGE = 12.0;
    private static final double TRAIL_REACH = 18.0;
    private static final double CATCH_RANGE = 12.0;

    private final PathfinderMob mob;
    private final double speed;
    private ServerPlayer prey;
    private BloodTrail.Drop drop;
    private int timeout;
    private int cooldown;

    public FollowBloodGoal(PathfinderMob mob, double speed) {
        this.mob = mob;
        this.speed = speed;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (mob.getTarget() != null || --cooldown > 0) {
            return false;
        }
        cooldown = 10 + mob.getRandom().nextInt(10);
        BloodTrail.Lead lead = BloodTrail.sniff(mob, SCENT_RANGE * Threat.blood(mob));
        if (lead == null || Disguise.fools(mob, lead.player())) {
            return false;
        }
        prey = lead.player();
        drop = lead.drop();
        return true;
    }

    @Override
    public void start() {
        timeout = 900;
        walk();
    }

    @Override
    public boolean canContinueToUse() {
        return mob.getTarget() == null && timeout > 0 && drop != null && prey != null && prey.isAlive() && !Disguise.fools(mob, prey);
    }

    @Override
    public void tick() {
        timeout--;
        if (mob.tickCount % 10 != 0) {
            return;
        }
        double reach = CATCH_RANGE * Disguise.sight(prey);
        if (mob.distanceToSqr(prey) < reach * reach && !prey.isCreative() && !prey.isSpectator()) {
            mob.setTarget(prey);
            return;
        }
        if (mob.distanceToSqr(drop.pos()) < 6.25 || mob.getNavigation().isDone()) {
            BloodTrail.Drop next = BloodTrail.ahead(prey, mob, drop.time(), TRAIL_REACH);
            if (next == null) {
                drop = null;
                return;
            }
            drop = next;
            walk();
        }
    }

    private void walk() {
        mob.getNavigation().moveTo(drop.pos().x, drop.pos().y, drop.pos().z, speed);
    }

    @Override
    public void stop() {
        prey = null;
        drop = null;
        cooldown = 40;
    }
}
