package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.block.SeatBlock;
import com.eygarxion.deadmeridian.block.SeatMultiBlock;
import com.eygarxion.deadmeridian.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.vehicle.DismountHelper;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;


public class Seat extends Entity {
    private static final double HIP_HEIGHT = 0.15;
    private static final float TURN_LIMIT = 100.0F;
    private BlockPos anchor;

    public Seat(EntityType<? extends Seat> type, Level level) {
        super(type, level);
        noPhysics = true;
    }

    public Seat(Level level, BlockPos pos, double height, Direction facing) {
        this(level, pos, height, facing, 0.0);
    }

    public Seat(Level level, BlockPos pos, double height, Direction facing, double back) {
        this(ModEntities.SEAT.get(), level);
        setPos(pos.getX() + 0.5 - facing.getStepX() * back, pos.getY() + height - HIP_HEIGHT, pos.getZ() + 0.5 - facing.getStepZ() * back);
        setYRot(facing.toYRot());
        anchor = pos.immutable();
    }

    private BlockPos anchor() {
        return anchor != null ? anchor : blockPosition();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide && (getPassengers().isEmpty() || !seatAt(anchor()))) {
            ejectPassengers();
            discard();
        }
    }

    private boolean seatAt(BlockPos pos) {
        var block = level().getBlockState(pos).getBlock();
        return block instanceof SeatBlock || block instanceof SeatMultiBlock;
    }

    @Override
    protected void addPassenger(Entity passenger) {
        super.addPassenger(passenger);
        passenger.setYRot(getYRot());
        passenger.setYHeadRot(getYRot());
    }

    @Override
    protected void positionRider(Entity passenger, MoveFunction move) {
        super.positionRider(passenger, move);
        clampTurn(passenger);
    }

    @Override
    public void onPassengerTurned(Entity passenger) {
        clampTurn(passenger);
    }

    private void clampTurn(Entity passenger) {
        passenger.setYBodyRot(getYRot());
        float offset = Mth.wrapDegrees(passenger.getYRot() - getYRot());
        float clamped = Mth.clamp(offset, -TURN_LIMIT, TURN_LIMIT);
        passenger.yRotO += clamped - offset;
        passenger.setYRot(passenger.getYRot() + clamped - offset);
        passenger.setYHeadRot(passenger.getYRot());
    }

    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity passenger) {
        Direction front = getDirection();
        for (Direction side : new Direction[]{front, front.getClockWise(), front.getCounterClockWise(), front.getOpposite()}) {
            Vec3 spot = DismountHelper.findSafeDismountLocation(passenger.getType(), level(), anchor().relative(side), true);
            if (spot != null) {
                return spot;
            }
        }
        return new Vec3(getX(), blockPosition().getY() + 1.0, getZ());
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        anchor = NbtUtils.readBlockPos(tag, "Anchor").orElse(null);
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        if (anchor != null) {
            tag.put("Anchor", NbtUtils.writeBlockPos(anchor));
        }
    }
}
