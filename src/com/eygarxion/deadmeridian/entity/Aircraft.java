package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.fuel.Fuel;
import com.eygarxion.deadmeridian.skill.Capstones;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.HasCustomInventoryScreen;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.EntityMountEvent;

import java.util.function.Consumer;
import java.util.function.Supplier;

public class Aircraft extends Entity implements HasCustomInventoryScreen {
    public static Supplier<float[]> controls = () -> new float[3];
    private static final EntityDataAccessor<Integer> FUEL = SynchedEntityData.defineId(Aircraft.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> DAMAGE = SynchedEntityData.defineId(Aircraft.class, EntityDataSerializers.FLOAT);
    private static final float FUEL_RATE = 0.7F;

    private float burned;
    private final VehicleBag bag;
    public final Kind kind;
    private final Supplier<? extends Item> drop;
    private int lerpSteps;
    private double lerpX;
    private double lerpY;
    private double lerpZ;
    private double lerpYRot;
    public float rotor;
    public float rotorO;
    public float tilt;
    public float tiltO;
    public float roll;
    public float rollO;
    private float yawSpeed;
    private float yawStep;
    private float spin;
    public static Consumer<Aircraft> sound = aircraft -> {
    };

    public Aircraft(EntityType<? extends Aircraft> type, Level level, Kind kind, Supplier<? extends Item> drop) {
        super(type, level);
        this.kind = kind;
        this.drop = drop;
        this.blocksBuilding = true;
        this.bag = new VehicleBag(this, kind.rows, "container.deadmeridian." + (kind == Kind.HUEY ? "huey" : "gyrocopter"));
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(FUEL, 0);
        builder.define(DAMAGE, 0.0F);
    }

    public int fuel() {
        return entityData.get(FUEL);
    }

    public boolean engine() {
        return fuel() > 0 && getControllingPassenger() != null && !flooded();
    }

    public boolean flooded() {
        return getFluidHeight(FluidTags.WATER) > 0.6;
    }

    @Override
    public boolean canBeCollidedWith() {
        return true;
    }

    @Override
    public boolean isPickable() {
        return !isRemoved();
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (isInvulnerableTo(source) || level().isClientSide || isRemoved()) {
            return true;
        }
        if (source.getEntity() instanceof Player player && player.getAbilities().instabuild) {
            bag.spill();
            discard();
            return true;
        }
        if (getPassengers().contains(source.getEntity())) {
            return false;
        }
        entityData.set(DAMAGE, entityData.get(DAMAGE) + amount * (source.getEntity() instanceof Player ? 4.0F : 1.0F));
        markHurt();
        if (entityData.get(DAMAGE) > kind.health) {
            ejectPassengers();
            bag.spill();
            spawnAtLocation(new ItemStack(drop.get()));
            discard();
        }
        return true;
    }

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        if (Fuel.fuels(player.getItemInHand(hand))) {
            if (fuel() >= kind.tank) {
                if (!level().isClientSide) {
                    player.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.full"), true);
                }
                return InteractionResult.sidedSuccess(level().isClientSide);
            }
            if (!level().isClientSide) {
                entityData.set(FUEL, fuel() + Fuel.pour(player, hand, fuel(), kind.tank));
                playSound(SoundEvents.BUCKET_EMPTY, 1.0F, 0.8F);
                player.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.fuel", fuel() * 100 / kind.tank), true);
            }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (player.isSecondaryUseActive()) {
            bag.open(player);
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (getPassengers().size() >= kind.seats) {
            return InteractionResult.PASS;
        }
        if (!level().isClientSide) {
            return player.startRiding(this) ? InteractionResult.CONSUME : InteractionResult.PASS;
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void openCustomInventoryScreen(Player player) {
        bag.open(player);
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return getPassengers().size() < kind.seats;
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override
    protected void positionRider(Entity passenger, Entity.MoveFunction move) {
        int index = getPassengers().indexOf(passenger);
        Vec3 seat = kind.seat[Math.max(0, Math.min(index, kind.seat.length - 1))].scale(kind.scale).yRot(-getYRot() * Mth.DEG_TO_RAD);
        Vec3 attach = passenger.getVehicleAttachmentPoint(this);
        move.accept(passenger, getX() + seat.x - attach.x, getY() + seat.y - attach.y, getZ() + seat.z - attach.z);
        if (yawStep != 0.0F) {
            passenger.setYRot(passenger.getYRot() + yawStep);
            passenger.setYHeadRot(passenger.getYHeadRot() + yawStep);
        }
        if (passenger instanceof LivingEntity living) {
            living.setYBodyRot(getYRot());
        }
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
        return Vec3.ZERO;
    }

    @Override
    public void onPassengerTurned(Entity passenger) {
        if (passenger != getControllingPassenger()) {
            passenger.setYBodyRot(getYRot());
        }
    }

    @Override
    public void tick() {
        super.tick();
        rotorO = rotor;
        tiltO = tilt;
        rollO = roll;
        boolean running = engine();
        spin = Mth.lerp(0.04F, spin, running ? 1.0F : getDeltaMovement().y < -0.1 ? 0.5F : 0.0F);
        rotor += spin * 1.1F;
        tickLerp();
        float yawBefore = getYRot();
        if (isControlledByLocalInstance()) {
            fly(running);
            move(MoverType.SELF, getDeltaMovement());
        } else {
            setDeltaMovement(Vec3.ZERO);
        }
        yawStep = Mth.wrapDegrees(getYRot() - yawBefore);
        checkInsideBlocks();
        if (!level().isClientSide) {
            serverTick(running);
        } else {
            sound.accept(this);
            if (running && tickCount % 3 == 0) {
                Vec3 exhaust = Vec3.directionFromRotation(0.0F, getYRot()).scale(kind == Kind.HUEY ? -2.1 : -1.9);
                level().addParticle(ParticleTypes.SMOKE, getX() + exhaust.x, getY() + (kind == Kind.HUEY ? 3.2 : 0.85), getZ() + exhaust.z, 0.0,
                        0.04, 0.0);
            }
        }
    }

    private void fly(boolean running) {
        float[] input = getControllingPassenger() instanceof Player player && player.isLocalPlayer() ? controls.get() : new float[3];
        Vec3 motion = getDeltaMovement();
        boolean low = onGround() || nearGround();
        if (running) {
            float power = Mth.clamp(spin, 0.0F, 1.0F);
            yawSpeed = yawSpeed * 0.86F - input[1] * kind.turn * (low && input[2] <= 0.0F ? 0.6F : 1.0F);
            setYRot(getYRot() + yawSpeed);
            Vec3 facing = Vec3.directionFromRotation(0.0F, getYRot());
            double speed = low && input[2] <= 0.0F ? input[0] * 0.08 : input[0] * kind.speed;
            Vec3 flat = new Vec3(motion.x, 0.0, motion.z);
            Vec3 wanted = facing.scale(speed);
            Vec3 next = flat.add(wanted.subtract(flat).scale(input[0] != 0.0F ? 0.035 : 0.02));
            double lift = motion.y + (input[2] * kind.climb * power - motion.y) * 0.12;
            if (input[2] == 0.0F) {
                lift = motion.y * 0.85 + Math.sin(tickCount * 0.08) * 0.002;
            }
            setDeltaMovement(next.x, lift, next.z);
            double forward = next.dot(facing) / kind.speed;
            tilt = Mth.lerp(0.08F, tilt, (float) (input[0] * 7.0F + forward * 4.0));
            roll = Mth.lerp(0.1F, roll, Mth.clamp(-yawSpeed * 4.0F, -14.0F, 14.0F));
        } else if (flooded()) {
            yawSpeed *= 0.7F;
            setDeltaMovement(motion.x * 0.8, Math.max(-0.08, motion.y - 0.012), motion.z * 0.8);
            tilt = Mth.lerp(0.05F, tilt, 12.0F);
            roll = Mth.lerp(0.05F, roll, 6.0F);
        } else {
            yawSpeed *= 0.8F;
            double maxFall = getControllingPassenger() != null ? -0.3 : -0.8;
            setDeltaMovement(motion.x * 0.98, Math.max(maxFall, motion.y - 0.035), motion.z * 0.98);
            tilt = Mth.lerp(0.08F, tilt, 0.0F);
            roll = Mth.lerp(0.08F, roll, 0.0F);
        }
        if (onGround()) {
            Vec3 ground = getDeltaMovement();
            setDeltaMovement(ground.x * 0.5, Math.max(ground.y, -0.02), ground.z * 0.5);
            tilt = Mth.lerp(0.2F, tilt, 0.0F);
            roll = Mth.lerp(0.2F, roll, 0.0F);
        }
    }

    public boolean nearGround() {
        return !level().noCollision(this, getBoundingBox().move(0.0, -0.5, 0.0));
    }

    private void serverTick(boolean running) {
        if (running && !onGround()) {
            burned += FUEL_RATE * Capstones.fuel(getControllingPassenger());
            if (burned >= 1.0F) {
                burned--;
                entityData.set(FUEL, fuel() - 1);
            }
            if (fuel() == 0 && getControllingPassenger() instanceof Player pilot) {
                pilot.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.empty"), true);
            }
        }
        if (flooded() && tickCount % 20 == 0) {
            entityData.set(DAMAGE, entityData.get(DAMAGE) + kind.health / 15.0F);
            if (getControllingPassenger() instanceof Player pilot) {
                pilot.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.flooded"), true);
            }
            if (entityData.get(DAMAGE) > kind.health) {
                ejectPassengers();
                bag.spill();
                playSound(SoundEvents.ZOMBIE_BREAK_WOODEN_DOOR, 1.0F, 0.6F);
                discard();
                return;
            }
        } else if (getControllingPassenger() instanceof Player pilot && tickCount % 20 == 0) {
            pilot.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.status", fuel() * 100 / kind.tank,
                    Math.max(0, Math.round((kind.health - entityData.get(DAMAGE)) * 100.0F / kind.health))), true);
        }
        for (Entity passenger : getPassengers()) {
            passenger.resetFallDistance();
        }
        if (entityData.get(DAMAGE) > 0.0F && tickCount % 200 == 0) {
            entityData.set(DAMAGE, Math.max(0.0F, entityData.get(DAMAGE) - 1.0F));
        }
    }

    public static void onMount(EntityMountEvent event) {
        if (event.isDismounting() && event.getEntityBeingMounted() instanceof Aircraft aircraft && !aircraft.mayLeave()
                && event.getEntityMounting().isAlive() && !event.getEntityMounting().isRemoved()) {
            event.setCanceled(true);
        }
    }

    public boolean mayLeave() {
        return isRemoved() || !isAlive() || onGround() || nearGround() || isInWater();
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
        lerpSteps = 10;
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
    public AABB getBoundingBoxForCulling() {
        return super.getBoundingBoxForCulling().inflate(kind == Kind.HUEY ? 5.5 : 3.0);
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(drop.get());
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        entityData.set(FUEL, tag.getInt("Fuel"));
        entityData.set(DAMAGE, tag.getFloat("Damage"));
        bag.load(tag, registryAccess());
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        tag.putInt("Fuel", fuel());
        tag.putFloat("Damage", entityData.get(DAMAGE));
        bag.save(tag, registryAccess());
    }

    public enum Kind {
        GYROCOPTER(2, 1, 40.0F, 0.6325, 0.28, 0.55F, 6000, 1.15F, new Vec3[]{new Vec3(0.0, 0.69, 0.62), new Vec3(0.0, 0.81, -0.56)}),
        HUEY(5, 2, 60.0F, 0.806, 0.3, 0.4F, 9000, 1.3F, new Vec3[]{new Vec3(0.375, 0.94, 0.875), new Vec3(-0.375, 0.94, 0.875),
                new Vec3(0.55, 0.94, -0.75), new Vec3(-0.55, 0.94, -0.75), new Vec3(0.0, 0.94, -0.75)});

        public final int seats;
        public final int rows;
        public final float health;
        public final double speed;
        public final double climb;
        public final float turn;
        public final int tank;
        public final float scale;
        final Vec3[] seat;

        Kind(int seats, int rows, float health, double speed, double climb, float turn, int tank, float scale, Vec3[] seat) {
            this.scale = scale;
            this.seats = seats;
            this.rows = rows;
            this.health = health;
            this.speed = speed;
            this.climb = climb;
            this.turn = turn;
            this.tank = tank;
            this.seat = seat;
        }
    }
}
