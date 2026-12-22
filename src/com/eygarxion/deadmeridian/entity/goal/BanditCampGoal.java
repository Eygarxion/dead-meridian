package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;


public class BanditCampGoal extends Goal {
    private static final double RING = 2.3;
    private static final double REACH = 24.0;

    private final Bandit bandit;
    private BlockPos fire;
    private Vec3 seat;
    private int repath;
    private int fidget;

    public BanditCampGoal(Bandit bandit) {
        this.bandit = bandit;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (bandit.getTarget() != null || bandit.tickCount % 10 != 0) {
            return false;
        }
        fire = bandit.chief().campfire();
        return fire != null && bandit.distanceToSqr(fire.getCenter()) < REACH * REACH;
    }

    @Override
    public boolean canContinueToUse() {
        return bandit.getTarget() == null && bandit.hurtTime == 0 && fire != null && fire.equals(bandit.chief().campfire());
    }

    @Override
    public void start() {
        seat = seat();
        repath = 0;
        fidget = 200 + bandit.getRandom().nextInt(400);
    }

    private Vec3 seat() {
        List<Bandit> circle = new ArrayList<>(bandit.squadmates(REACH));
        circle.add(bandit);
        circle.sort(Comparator.comparing(Bandit::getUUID));
        int index = circle.indexOf(bandit);
        double angle = Math.PI * 2.0 * index / circle.size() + (bandit.squadId().getLeastSignificantBits() & 7) * 0.4;
        Vec3 center = fire.getBottomCenter();
        return new Vec3(center.x + Math.cos(angle) * RING, center.y, center.z + Math.sin(angle) * RING);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        Vec3 center = fire.getCenter();
        double distance = bandit.position().distanceToSqr(seat.x, bandit.getY(), seat.z);
        if (distance > 0.6) {
            bandit.setSitting(false);
            if (--repath <= 0) {
                repath = 20;
                bandit.getNavigation().moveTo(seat.x, seat.y, seat.z, 0.9);
            }
            if (bandit.getNavigation().isDone() && distance < 4.0) {
                bandit.getMoveControl().setWantedPosition(seat.x, seat.y, seat.z, 0.6);
            }
            return;
        }
        bandit.getNavigation().stop();
        float yaw = (float) Math.toDegrees(Math.atan2(center.z - bandit.getZ(), center.x - bandit.getX())) - 90.0F;
        bandit.setYRot(yaw);
        bandit.setYBodyRot(yaw);
        bandit.setSitting(true);
        if (bandit.talking()) {
            return;
        }
        if (--fidget <= 0) {
            fidget = 200 + bandit.getRandom().nextInt(400);
        }
        if (fidget > 40) {
            bandit.getLookControl().setLookAt(center.x, center.y, center.z, 10.0F, 30.0F);
        }
    }

    @Override
    public void stop() {
        bandit.setSitting(false);
        bandit.getNavigation().stop();
        fire = null;
        seat = null;
    }
}
