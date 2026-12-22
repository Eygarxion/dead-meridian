package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Soldier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import java.util.EnumSet;


public class SentryGoal extends Goal {
    private static final double SLACK = 1.2;
    private static final float SWEEP = 35.0F;

    private final Soldier soldier;
    private int repath;

    public SentryGoal(Soldier soldier) {
        this.soldier = soldier;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        return soldier.sentry() && soldier.getTarget() == null;
    }

    @Override
    public void stop() {
        soldier.getNavigation().stop();
    }

    @Override
    public void tick() {
        Vec3 post = Vec3.atBottomCenterOf(soldier.post());
        double dx = soldier.getX() - post.x;
        double dz = soldier.getZ() - post.z;
        if (dx * dx + dz * dz > SLACK * SLACK) {
            if (--repath <= 0) {
                repath = 20;
                soldier.getNavigation().moveTo(post.x, post.y, post.z, 1.0);
            }
            return;
        }
        soldier.getNavigation().stop();
        float yaw = soldier.watchYaw() + Mth.sin(soldier.tickCount * 0.015F) * SWEEP;
        Vec3 look = Vec3.directionFromRotation(0.0F, yaw).scale(10.0);
        soldier.getLookControl().setLookAt(soldier.getX() + look.x, soldier.getEyeY(), soldier.getZ() + look.z, 10.0F, 30.0F);
        soldier.setYBodyRot(Mth.approachDegrees(soldier.yBodyRot, yaw, 4.0F));
    }
}
