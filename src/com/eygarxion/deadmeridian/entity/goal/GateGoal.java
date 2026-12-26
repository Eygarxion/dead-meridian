package com.eygarxion.deadmeridian.entity.goal;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.pathfinder.Node;
import net.minecraft.world.level.pathfinder.Path;

public class GateGoal extends Goal {
    private final PathfinderMob mob;
    private BlockPos gate;
    private int linger;

    public GateGoal(PathfinderMob mob) {
        this.mob = mob;
    }

    @Override
    public boolean canUse() {
        Path path = mob.getNavigation().getPath();
        if (path == null || path.isDone()) {
            return false;
        }
        for (int i = path.getNextNodeIndex(); i < Math.min(path.getNextNodeIndex() + 2, path.getNodeCount()); i++) {
            Node node = path.getNode(i);
            BlockPos pos = node.asBlockPos();
            if (mob.distanceToSqr(pos.getX() + 0.5, mob.getY(), pos.getZ() + 0.5) < 4.0
                    && GateNavigation.closedGate(mob.level().getBlockState(pos))) {
                gate = pos;
                return true;
            }
        }
        return false;
    }

    @Override
    public boolean canContinueToUse() {
        return gate != null && linger > 0;
    }

    @Override
    public void start() {
        linger = 40;
        toggle(true);
    }

    @Override
    public void tick() {
        if (mob.distanceToSqr(gate.getX() + 0.5, mob.getY(), gate.getZ() + 0.5) > 6.25) {
            linger--;
        }
    }

    @Override
    public void stop() {
        toggle(false);
        gate = null;
    }

    private void toggle(boolean open) {
        BlockState state = mob.level().getBlockState(gate);
        if (state.getBlock() instanceof FenceGateBlock && state.getValue(FenceGateBlock.OPEN) != open) {
            if (open) {
                state = state.setValue(FenceGateBlock.FACING, mob.getDirection());
            }
            mob.level().setBlock(gate, state.setValue(FenceGateBlock.OPEN, open), 10);
            mob.level().playSound(null, gate, open ? SoundEvents.FENCE_GATE_OPEN : SoundEvents.FENCE_GATE_CLOSE, SoundSource.BLOCKS, 1.0F, 1.0F);
            mob.level().gameEvent(mob, open ? GameEvent.BLOCK_OPEN : GameEvent.BLOCK_CLOSE, gate);
        }
    }
}
