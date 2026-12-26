package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.entity.Seat;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;

public class SeatMultiBlock extends MultiDecorBlock {
    private final double height;
    private final double back;
    private final int[] parts;

    public SeatMultiBlock(Properties properties, Footprint footprint, double height, double back, int... parts) {
        super(properties, footprint, true);
        this.height = height / 16.0;
        this.back = back;
        this.parts = parts;
    }

    private boolean seatable(int part) {
        for (int p : parts) {
            if (p == part) {
                return true;
            }
        }
        return false;
    }

    @Override
    public boolean usable(BlockState state) {
        return seatable(state.getValue(footprint.part)) || super.usable(state);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        int part = state.getValue(footprint.part);
        if (!seatable(part) || player.isPassenger() || player.isSecondaryUseActive()
                || !level.getEntitiesOfClass(Seat.class, new AABB(pos).inflate(0.0, 1.0, 0.0)).isEmpty()) {
            return super.useWithoutItem(state, level, pos, player, hit);
        }
        if (!level.isClientSide) {
            Seat seat = new Seat(level, pos, height, state.getValue(FACING), back);
            level.addFreshEntity(seat);
            player.startRiding(seat);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
