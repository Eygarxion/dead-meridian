package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.block.DecorBlock;
import com.eygarxion.deadmeridian.compat.Downed;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import com.eygarxion.deadmeridian.registry.ModEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;

public class Wheelchair extends Entity {
    private static final double SEAT = 0.2875;
    private static final double FORWARD = 0.12;
    private static final double BACKWARD = 0.06;
    private static final float TURN = 3.2F;
    private static final double GRIP = 1.05;
    private static final double PUSH_LIMIT = 0.45;
    private static final double GRIP_REACH = 3.0;
    private static final int STUCK_TICKS = 15;
    private static final EntityDataAccessor<Integer> PUSHER = SynchedEntityData.defineId(Wheelchair.class, EntityDataSerializers.INT);
    private static final Map<Integer, Long> HELD = new HashMap<>();

    private float yawSpeed;
    private float yawStep;
    private int empty;
    private int stuck;
    public float wheel;
    public float wheelO;
    private int lerpSteps;
    private double lerpX;
    private double lerpY;
    private double lerpZ;
    private double lerpYRot;

    public Wheelchair(EntityType<? extends Wheelchair> type, Level level) {
        super(type, level);
    }

    public Wheelchair(Level level, BlockPos pos, Direction facing) {
        this(ModEntities.WHEELCHAIR.get(), level);
        setPos(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5);
        setYRot(facing.toYRot());
        yRotO = getYRot();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(PUSHER, 0);
    }

    public Player pusher() {
        int id = entityData.get(PUSHER);
        return id != 0 && level().getEntity(id) instanceof Player player ? player : null;
    }

    public static boolean pushing(Player player) {
        Long seen = HELD.get(player.getId());
        return seen != null && Math.abs(player.level().getGameTime() - seen) <= 2L;
    }

    private void release(Player pusher, boolean notify) {
        entityData.set(PUSHER, 0);
        stuck = 0;
        if (notify && pusher != null) {
            pusher.displayClientMessage(Component.translatable("message.deadmeridian.wheelchair.release"), true);
        }
    }

    private boolean holds(Player pusher) {
        return pusher.isAlive() && !Downed.is(pusher) && !pusher.isSpectator() && !pusher.isPassenger() && !pusher.isShiftKeyDown() && isVehicle()
                && pusher.distanceToSqr(this) <= GRIP_REACH * GRIP_REACH;
    }

    @Override
    public boolean isPickable() {
        return !isRemoved();
    }

    @Override
    public boolean canBeCollidedWith() {
        return false;
    }

    @Override
    public float maxUpStep() {
        return 0.55F;
    }

    @Override
    public void move(MoverType type, Vec3 delta) {
        if (type == MoverType.PLAYER && !level().isClientSide) {
            setPos(getX() + delta.x, getY() + delta.y, getZ() + delta.z);
            setOnGround(!level().noCollision(this, getBoundingBox().move(0.0, -0.1, 0.0)));
            return;
        }
        super.move(type, delta);
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (isInvulnerableTo(source) || level().isClientSide || isRemoved() || getPassengers().contains(source.getEntity())) {
            return !level().isClientSide;
        }
        ejectPassengers();
        if (!(source.getEntity() instanceof Player player && player.getAbilities().instabuild)) {
            spawnAtLocation(new ItemStack(ModBlocks.WHEELCHAIR.get()));
        }
        playSound(SoundEvents.METAL_BREAK, 0.8F, 1.0F);
        discard();
        return true;
    }

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        if (isVehicle()) {
            if (hasPassenger(player) || player.isPassenger()) {
                return InteractionResult.PASS;
            }
            if (!level().isClientSide) {
                Player pusher = pusher();
                if (pusher == player) {
                    release(player, true);
                } else if (pusher == null && !player.isShiftKeyDown()) {
                    entityData.set(PUSHER, player.getId());
                    stuck = 0;
                    player.displayClientMessage(Component.translatable("message.deadmeridian.wheelchair.grab"), true);
                    level().playSound(null, blockPosition(), SoundEvents.CHAIN_PLACE, SoundSource.NEUTRAL, 0.5F, 1.2F);
                }
            }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (player.isSecondaryUseActive()) {
            return InteractionResult.PASS;
        }
        if (!level().isClientSide) {
            return player.startRiding(this) ? InteractionResult.CONSUME : InteractionResult.PASS;
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return entityData.get(PUSHER) == 0 && getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override
    protected void addPassenger(Entity passenger) {
        super.addPassenger(passenger);
        passenger.setYRot(getYRot());
        passenger.setYHeadRot(getYRot());
    }

    @Override
    protected void positionRider(Entity passenger, Entity.MoveFunction move) {
        Vec3 attach = passenger.getVehicleAttachmentPoint(this);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, getYRot()).scale(0.1);
        move.accept(passenger, getX() + ahead.x - attach.x, getY() + SEAT - attach.y, getZ() + ahead.z - attach.z);
        if (yawStep != 0.0F) {
            passenger.setYRot(passenger.getYRot() + yawStep);
            passenger.setYHeadRot(passenger.getYHeadRot() + yawStep);
        }
        clampTurn(passenger);
    }

    @Override
    public void onPassengerTurned(Entity passenger) {
        clampTurn(passenger);
    }

    private void clampTurn(Entity passenger) {
        passenger.setYBodyRot(getYRot());
        float delta = Mth.wrapDegrees(passenger.getYRot() - getYRot());
        float clamped = Mth.clamp(delta, -110.0F, 110.0F);
        passenger.yRotO += clamped - delta;
        passenger.setYRot(passenger.getYRot() + clamped - delta);
        passenger.setYHeadRot(passenger.getYRot());
    }

    @Override
    public void tick() {
        super.tick();
        wheelO = wheel;
        Player pusher = pusher();
        boolean pushed = pusher != null && (!level().isClientSide || pusher.isLocalPlayer());
        if (pusher != null && level().isClientSide) {
            HELD.put(pusher.getId(), level().getGameTime());
        }
        float yawBefore = getYRot();
        if (pushed) {
            lerpSteps = 0;
        } else {
            tickLerp();
            if (pusher == null) {
                yawBefore = getYRot();
            }
        }
        if (pushed) {
            follow(pusher);
        } else if (isControlledByLocalInstance()) {
            drive();
            move(MoverType.SELF, getDeltaMovement());
        } else {
            setDeltaMovement(Vec3.ZERO);
        }
        yawStep = Mth.wrapDegrees(getYRot() - yawBefore);
        Vec3 facing = Vec3.directionFromRotation(0.0F, getYRot());
        double speed = (getX() - xo) * facing.x + (getZ() - zo) * facing.z;
        wheel += (float) speed * 90.0F;
        checkInsideBlocks();
        if (!level().isClientSide) {
            if (entityData.get(PUSHER) != 0) {
                if (pusher == null || !holds(pusher)) {
                    release(pusher, pusher != null);
                } else if (pusher.distanceToSqr(this) > 4.84) {
                    if (++stuck > STUCK_TICKS) {
                        release(pusher, true);
                    }
                } else {
                    stuck = 0;
                }
            }
            if (isVehicle()) {
                empty = 0;
                if (Math.abs(speed) > 0.05 && onGround() && tickCount % 9 == 0) {
                    level().playSound(null, blockPosition(), SoundEvents.CHAIN_STEP, SoundSource.NEUTRAL, 0.35F, 0.7F + random.nextFloat() * 0.2F);
                }
            } else if (++empty > 10 && onGround()) {
                settle();
            }
        }
    }

    private void drive() {
        float[] input = getControllingPassenger() instanceof Player player && player.isLocalPlayer() ? Aircraft.controls.get() : new float[3];
        Vec3 motion = getDeltaMovement();
        yawSpeed = yawSpeed * 0.6F - input[1] * TURN * 0.4F;
        setYRot(getYRot() + yawSpeed);
        Vec3 facing = Vec3.directionFromRotation(0.0F, getYRot());
        double push = input[0] > 0.0F ? input[0] * FORWARD : input[0] * BACKWARD;
        if (isInWater()) {
            push *= 0.4;
        }
        Vec3 flat = new Vec3(motion.x, 0.0, motion.z);
        Vec3 next = flat.add(facing.scale(push).subtract(flat).scale(input[0] != 0.0F ? 0.18 : 0.25));
        double fall = onGround() ? -0.04 : Math.max(-0.9, motion.y - 0.08);
        setDeltaMovement(next.x, fall, next.z);
    }

    private void follow(Player pusher) {
        Vec3 look = Vec3.directionFromRotation(0.0F, pusher.getYRot());
        double dx = pusher.getX() + look.x * GRIP - getX();
        double dz = pusher.getZ() + look.z * GRIP - getZ();
        double gap = Math.sqrt(dx * dx + dz * dz);
        double scale = gap > PUSH_LIMIT ? PUSH_LIMIT / gap : 1.0;
        double fall = onGround() ? -0.04 : Math.max(-0.9, getDeltaMovement().y - 0.08);
        setYRot(Mth.rotLerp(0.45F, getYRot(), pusher.getYRot()));
        setDeltaMovement(dx * scale, fall, dz * scale);
        move(MoverType.SELF, getDeltaMovement());
    }

    private void settle() {
        BlockPos pos = blockPosition();
        BlockState state = level().getBlockState(pos);
        if (!state.canBeReplaced() || !state.getFluidState().isEmpty()) {
            return;
        }
        Direction facing = Direction.fromYRot(getYRot());
        level().setBlock(pos, ModBlocks.WHEELCHAIR.get().defaultBlockState().setValue(DecorBlock.FACING, facing), Block.UPDATE_ALL);
        discard();
    }

    private void tickLerp() {
        if (isControlledByLocalInstance()) {
            lerpSteps = 0;
            syncPacketPositionCodec(getX(), getY(), getZ());
        }
        if (lerpSteps > 0) {
            lerpPositionAndRotationStep(lerpSteps, lerpX, lerpY, lerpZ, lerpYRot, 0.0);
            lerpSteps--;
        }
    }

    @Override
    public void lerpTo(double x, double y, double z, float yRot, float xRot, int steps) {
        lerpX = x;
        lerpY = y;
        lerpZ = z;
        lerpYRot = yRot;
        lerpSteps = 6;
    }

    @Override
    public double lerpTargetX() {
        return lerpSteps > 0 ? lerpX : getX();
    }

    @Override
    public double lerpTargetY() {
        return lerpSteps > 0 ? lerpY : getY();
    }

    @Override
    public double lerpTargetZ() {
        return lerpSteps > 0 ? lerpZ : getZ();
    }

    @Override
    public float lerpTargetYRot() {
        return lerpSteps > 0 ? (float) lerpYRot : getYRot();
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(ModBlocks.WHEELCHAIR.get());
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
    }
}
