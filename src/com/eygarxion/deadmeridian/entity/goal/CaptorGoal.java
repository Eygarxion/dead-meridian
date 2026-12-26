package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Survivor;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class CaptorGoal extends Goal {
    private final Bandit bandit;
    private Survivor victim;
    private int recheck;
    private int fidget;

    public CaptorGoal(Bandit bandit) {
        this.bandit = bandit;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (bandit.captive() == null || bandit.getTarget() != null || !(bandit.level() instanceof ServerLevel level)) {
            return false;
        }
        Entity found = level.getEntity(bandit.captive());
        if (!(found instanceof Survivor survivor) || !survivor.isAlive() || survivor.free()) {
            bandit.release();
            return false;
        }
        victim = survivor;
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return bandit.getTarget() == null && victim != null && victim.isAlive() && !victim.free() && bandit.captive() != null;
    }

    @Override
    public void start() {
        recheck = 0;
        bandit.setSitting(false);
    }

    @Override
    public void stop() {
        bandit.setGrabbing(false);
        bandit.setAiming(false);
        bandit.setTalking(false);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        int role = bandit.captorRole();
        Vec3 spot = post(role);
        double far = role == Bandit.WATCH ? 3.0 : role == Bandit.GRAB ? 0.4 : 1.2;
        if (bandit.position().distanceToSqr(spot) > far * far) {
            if (--recheck <= 0) {
                recheck = 10;
                bandit.getNavigation().moveTo(spot.x, spot.y, spot.z, 0.8);
            }
        } else {
            bandit.getNavigation().stop();
        }
        bandit.getLookControl().setLookAt(victim.getX(), victim.getEyeY() - (victim.captivePose() == Survivor.Act.DEFEND ? 0.0 : 0.6),
                victim.getZ(), 30.0F, 30.0F);
        if (bandit.getNavigation().isDone()) {
            float yaw = (float) (Mth.atan2(victim.getZ() - bandit.getZ(), victim.getX() - bandit.getX()) * Mth.RAD_TO_DEG) - 90.0F;
            bandit.setYRot(Mth.approachDegrees(bandit.getYRot(), yaw, 10.0F));
            bandit.setYBodyRot(bandit.getYRot());
        }
        bandit.setAiming(role == Bandit.AIM && bandit.armed());
        bandit.setGrabbing(role == Bandit.GRAB && bandit.distanceToSqr(victim) < 4.0);
        if (role == Bandit.TAUNT && --fidget <= 0) {
            fidget = 40 + bandit.getRandom().nextInt(80);
            bandit.setTalking(bandit.getRandom().nextFloat() < 0.6F);
        }
    }

    private Vec3 post(int role) {
        float facing = victim.getYRot() * Mth.DEG_TO_RAD;
        double distance;
        float offset;
        switch (role) {
            case Bandit.GRAB -> {
                distance = 1.25;
                offset = 0.0F;
            }
            case Bandit.AIM -> {
                distance = 3.2;
                offset = 0.35F;
            }
            case Bandit.WATCH -> {
                distance = 11.0;
                offset = 0.6F + (bandit.getId() % 3) * 0.5F;
            }
            case Bandit.TAUNT -> {
                distance = 2.6;
                offset = (bandit.getId() % 2 == 0 ? -0.9F : 0.9F) + (bandit.getId() % 5) * 0.12F;
            }
            default -> {
                distance = 3.6;
                offset = bandit.getId() % 2 == 0 ? -1.6F : 1.6F;
            }
        }
        double angle = facing + offset;
        return new Vec3(victim.getX() - Math.sin(angle) * distance, victim.getY(), victim.getZ() + Math.cos(angle) * distance);
    }
}
