package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.entity.Seat;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;


public class SeatBlock extends DecorBlock implements Usable {
    private final double height;
    private final double back;

    public SeatBlock(Properties properties, double height, double[]... boxes) {
        this(properties, height, -0.1, boxes);
    }

    public SeatBlock(Properties properties, double height, double back, double[]... boxes) {
        super(properties, true, boxes);
        this.height = height / 16.0;
        this.back = back;
    }

    protected double seatBack() {
        return back;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player.isPassenger() || player.isSecondaryUseActive() || !level.getEntitiesOfClass(Seat.class, new AABB(pos)).isEmpty()) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide) {
            Seat seat = new Seat(level, pos, height, state.getValue(FACING), seatBack());
            level.addFreshEntity(seat);
            player.startRiding(seat);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
