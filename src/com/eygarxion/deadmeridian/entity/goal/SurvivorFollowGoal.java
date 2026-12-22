package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Survivor;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.pathfinder.PathType;
import java.util.EnumSet;


public class SurvivorFollowGoal extends Goal {
    private static final double START = 6.0;
    private static final double STOP = 3.0;
    private static final double CHILD_START = 3.5;
    private static final double CHILD_STOP = 1.8;
    private static final double TELEPORT = 28.0;
    private final Survivor survivor;
    private Player leader;
    private int repath;

    public SurvivorFollowGoal(Survivor survivor) {
        this.survivor = survivor;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (survivor.mode() != Survivor.Mode.FOLLOW || !survivor.free() || survivor.getTarget() != null) {
            return false;
        }
        Player player = survivor.leader();
        if (player == null || player.isSpectator() || !player.isAlive() || survivor.distanceToSqr(player) < near() * near()) {
            return false;
        }
        leader = player;
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return survivor.getTarget() == null && leader != null && leader.isAlive() && survivor.distanceToSqr(leader) > close() * close();
    }

    private double near() {
        return survivor.child() ? CHILD_START : START;
    }

    private double close() {
        return survivor.child() ? CHILD_STOP : STOP;
    }

    @Override
    public void start() {
        repath = 0;
        survivor.setPathfindingMalus(PathType.WATER, 0.0F);
    }

    @Override
    public void stop() {
        leader = null;
        survivor.getNavigation().stop();
        survivor.setPathfindingMalus(PathType.WATER, 8.0F);
    }

    @Override
    public void tick() {
        survivor.getLookControl().setLookAt(leader, 10.0F, survivor.getMaxHeadXRot());
        if (--repath > 0) {
            return;
        }
        repath = 10;
        double distance = survivor.distanceToSqr(leader);
        if (distance > TELEPORT * TELEPORT && leader.onGround()) {
            teleport();
            return;
        }
        double speed = leader.isCrouching() ? 0.55 : distance > 100.0 ? 1.25 : 1.0;
        survivor.getNavigation().moveTo(leader, speed);
    }

    private void teleport() {
        BlockPos base = leader.blockPosition();
        for (int i = 0; i < 10; i++) {
            BlockPos pos = base.offset(survivor.getRandom().nextInt(7) - 3, 0, survivor.getRandom().nextInt(7) - 3);
            if (survivor.level().getBlockState(pos.below()).isSolid() && survivor.level().noCollision(survivor, survivor.getBoundingBox().move(
                    pos.getX() + 0.5 - survivor.getX(), pos.getY() - survivor.getY(), pos.getZ() + 0.5 - survivor.getZ()))) {
                survivor.moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, survivor.getYRot(), survivor.getXRot());
                survivor.getNavigation().stop();
                return;
            }
        }
    }
}
