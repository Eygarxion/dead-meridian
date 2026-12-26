package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.fuel.Fuel;
import com.eygarxion.deadmeridian.network.MotorcycleWheelie;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.skill.Capstones;
import com.eygarxion.deadmeridian.world.Noise;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.HasCustomInventoryScreen;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.function.Consumer;

public class Motorcycle extends Entity implements HasCustomInventoryScreen {
    public static Consumer<Motorcycle> sound = bike -> {
    };
    private static final EntityDataAccessor<Integer> FUEL = SynchedEntityData.defineId(Motorcycle.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> DAMAGE = SynchedEntityData.defineId(Motorcycle.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> WHEELIE = SynchedEntityData.defineId(Motorcycle.class, EntityDataSerializers.BOOLEAN);
    public static final int TANK = 6000;
    public static final double TOP_SPEED = 0.74;
    private static final double REVERSE = 0.1;
    private static final float HEALTH = 30.0F;
    private static final float WHEEL_RADIUS = 0.40625F;
    public static final double REAR_AXLE = 0.84375;
    private static final double WHEELIE_SPEED = 0.16;
    private static final float WHEELIE_ANGLE = 36.0F;
    private static final Vec3[] SEATS = {new Vec3(0.0, 1.06, -0.38), new Vec3(0.0, 1.06, -0.86)};

    private final VehicleBag bag = new VehicleBag(this, 2, "container.deadmeridian.motorcycle");
    private float burned;
    private float yawSpeed;
    private boolean wasGrounded;
    private boolean lifting;
    private float yawStep;
    private Vec3 last;
    private int lerpSteps;
    private double lerpX;
    private double lerpY;
    private double lerpZ;
    private double lerpYRot;
    public float wheel;
    public float wheelO;
    public float steer;
    public float steerO;
    public float lean;
    public float leanO;
    public float pitch;
    public float pitchO;
    public float rise;
    public float riseO;
    public float rev;

    public Motorcycle(EntityType<? extends Motorcycle> type, Level level) {
        super(type, level);
        this.blocksBuilding = true;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(FUEL, 0);
        builder.define(DAMAGE, 0.0F);
        builder.define(WHEELIE, false);
    }

    public boolean wheelie() {
        return isControlledByLocalInstance() ? lifting : entityData.get(WHEELIE);
    }

    public void wheelie(boolean lifted) {
        entityData.set(WHEELIE, lifted);
    }

    public int fuel() {
        return entityData.get(FUEL);
    }

    public boolean engine() {
        return fuel() > 0 && getControllingPassenger() != null && !flooded();
    }

    public boolean flooded() {
        return getFluidHeight(FluidTags.WATER) > 0.7;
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
    public float maxUpStep() {
        return 1.05F;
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
        wear(amount * (source.getEntity() instanceof Player ? 4.0F : 1.0F));
        markHurt();
        return true;
    }

    private void wear(float amount) {
        entityData.set(DAMAGE, entityData.get(DAMAGE) + amount);
        if (entityData.get(DAMAGE) > HEALTH) {
            ejectPassengers();
            playSound(SoundEvents.ITEM_BREAK, 1.0F, 0.6F);
            bag.spill();
            spawnAtLocation(new ItemStack(ModItems.MOTORCYCLE.get()));
            discard();
        }
    }

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        if (Fuel.fuels(player.getItemInHand(hand))) {
            if (!level().isClientSide) {
                if (fuel() >= TANK) {
                    player.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.full"), true);
                } else {
                    entityData.set(FUEL, fuel() + Fuel.pour(player, hand, fuel(), TANK));
                    playSound(SoundEvents.BUCKET_EMPTY, 1.0F, 0.8F);
                    player.displayClientMessage(Component.translatable("message.deadmeridian.aircraft.fuel", fuel() * 100 / TANK), true);
                }
            }
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (player.isSecondaryUseActive()) {
            bag.open(player);
            return InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (getPassengers().size() >= SEATS.length) {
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
        return getPassengers().size() < SEATS.length;
    }

    @Override
    public LivingEntity getControllingPassenger() {
        return getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override
    protected void positionRider(Entity passenger, Entity.MoveFunction move) {
        int index = Mth.clamp(getPassengers().indexOf(passenger), 0, SEATS.length - 1);
        Vec3 seat = SEATS[index].yRot(-getYRot() * Mth.DEG_TO_RAD);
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
        passenger.setYBodyRot(getYRot());
    }

    @Override
    public void move(MoverType type, Vec3 delta) {
        if (type == MoverType.PLAYER && !level().isClientSide) {
            setPos(getX() + delta.x, getY() + delta.y, getZ() + delta.z);
            setOnGround(near(0.1));
            return;
        }
        if (!onGround() && delta.y <= 0.0 && delta.horizontalDistanceSqr() > 0.0025 && near(0.6)) {
            setOnGround(true);
        }
        super.move(type, delta);
    }

    private boolean near(double depth) {
        return !level().noCollision(this, getBoundingBox().move(0.0, -depth, 0.0));
    }

    @Override
    public void tick() {
        super.tick();
        wheelO = wheel;
        steerO = steer;
        leanO = lean;
        pitchO = pitch;
        riseO = rise;
        boolean running = engine();
        tickLerp();
        float yawBefore = getYRot();
        if (isControlledByLocalInstance()) {
            drive(running);
            move(MoverType.SELF, getDeltaMovement());
        } else {
            setDeltaMovement(Vec3.ZERO);
        }
        yawStep = Mth.wrapDegrees(getYRot() - yawBefore);
        checkInsideBlocks();
        if (level().isClientSide) {
            animate(running);
        } else {
            serverTick(running);
        }
    }

    private void drive(boolean running) {
        float[] input = getControllingPassenger() instanceof Player player && player.isLocalPlayer() ? Aircraft.controls.get() : new float[3];
        Vec3 motion = getDeltaMovement();
        Vec3 facing = Vec3.directionFromRotation(0.0F, getYRot());
        double speed = motion.x * facing.x + motion.z * facing.z;
        boolean grounded = onGround();
        boolean brake = input[2] > 0.0F;
        double target = 0.0;
        double grip = brake ? 0.05 : 0.006;
        if (running && !brake && input[0] > 0.0F) {
            target = TOP_SPEED;
            grip = speed < 0.0 ? 0.05 : 0.02 - 0.012 * Math.min(1.0, speed / TOP_SPEED);
        } else if (!running && !brake && input[0] > 0.0F) {
            target = 0.07;
            grip = 0.01;
        } else if (!brake && input[0] < 0.0F) {
            target = speed > 0.04 || !running ? 0.0 : -REVERSE;
            grip = speed > 0.04 ? 0.045 : 0.012;
        }
        if (!grounded) {
            grip *= 0.15;
        }
        speed += Mth.clamp(target - speed, -grip, grip);
        if (isInWater()) {
            speed *= 0.86;
        }
        boolean lift = running && !brake && input[0] > 0.0F && input[2] < 0.0F && speed > WHEELIE_SPEED && !isInWater();
        if (lift != lifting) {
            lifting = lift;
            if (level().isClientSide) {
                PacketDistributor.sendToServer(new MotorcycleWheelie(lift));
            }
        }
        float share = (float) Math.min(1.0, Math.abs(speed) / TOP_SPEED);
        float bite = (float) Math.min(1.0, Math.abs(speed) / 0.08);
        float rate = Mth.lerp(share, 5.2F, 2.4F) * bite * (speed < 0.0 ? -1.0F : 1.0F) * (lifting ? 0.45F : 1.0F);
        yawSpeed = yawSpeed * 0.72F - input[1] * rate * 0.28F * (grounded ? 1.0F : 0.3F);
        setYRot(getYRot() + yawSpeed);
        facing = Vec3.directionFromRotation(0.0F, getYRot());
        double fall = grounded ? -0.08 : Math.max(-1.6, motion.y - 0.08);
        if (!grounded && wasGrounded && motion.y <= 0.0 && Math.abs(speed) > 0.12 && near(1.3)) {
            fall = -1.3;
        }
        wasGrounded = grounded;
        setDeltaMovement(facing.x * speed, fall, facing.z * speed);
    }

    private void animate(boolean running) {
        Vec3 facing = Vec3.directionFromRotation(0.0F, getYRot());
        double moved = (getX() - xo) * facing.x + (getZ() - zo) * facing.z;
        float turn = Mth.wrapDegrees(getYRot() - yRotO);
        float share = (float) Math.min(1.0, Math.abs(moved) / TOP_SPEED);
        wheel += (float) moved / WHEEL_RADIUS;
        steer = Mth.lerp(0.3F, steer, Mth.clamp(turn * 7.0F, -32.0F, 32.0F) * (1.0F - 0.6F * share));
        lean = Mth.lerp(0.2F, lean, Mth.clamp(-turn * 9.0F * share, -30.0F, 30.0F));
        pitch = Mth.lerp(0.25F, pitch,
                onGround() ? Mth.clamp((float) (getY() - yo) * 26.0F, -16.0F, 16.0F) : Mth.clamp((float) (getY() - yo) * 18.0F, -24.0F, 12.0F));
        rise = Mth.lerp(wheelie() ? 0.16F : 0.28F, rise, wheelie() ? WHEELIE_ANGLE : 0.0F);
        rev = Mth.lerp(0.15F, rev, running ? 0.12F + 0.88F * share : 0.0F);
        sound.accept(this);
        if (running && tickCount % 2 == 0) {
            Vec3 pipe = facing.scale(-1.2).add(facing.z * 0.3, 0.6, -facing.x * 0.3);
            level().addParticle(ParticleTypes.SMOKE, getX() + pipe.x, getY() + pipe.y, getZ() + pipe.z, -facing.x * 0.03, 0.02, -facing.z * 0.03);
        }
    }

    private void serverTick(boolean running) {
        Vec3 now = position();
        double moved = last == null ? 0.0 : Math.sqrt((now.x - last.x) * (now.x - last.x) + (now.z - last.z) * (now.z - last.z));
        last = now;
        LivingEntity driver = getControllingPassenger();
        if (driver == null && entityData.get(WHEELIE)) {
            entityData.set(WHEELIE, false);
        }
        if (running) {
            burned += (0.04F + 0.31F * (float) Math.min(1.0, moved / TOP_SPEED)) * Capstones.fuel(driver);
            if (burned >= 1.0F) {
                burned--;
                entityData.set(FUEL, fuel() - 1);
            }
            if (tickCount % 20 == 0) {
                Noise.emit((ServerLevel) level(), now, 14.0 + 14.0 * Math.min(1.0, moved / TOP_SPEED), driver);
            }
            if (moved > 0.3 && driver instanceof Player rider) {
                ram(rider, moved);
            }
        }
        if (driver instanceof Player rider && tickCount % 20 == 0) {
            String state = fuel() == 0 ? "message.deadmeridian.motorcycle.empty" : flooded() ? "message.deadmeridian.motorcycle.flooded"
                    : "message.deadmeridian.aircraft.status";
            rider.displayClientMessage(Component.translatable(state, (fuel() * 100 + TANK - 1) / TANK,
                    Math.max(0, Math.round((HEALTH - entityData.get(DAMAGE)) * 100.0F / HEALTH))), true);
        }
        for (Entity passenger : getPassengers()) {
            passenger.resetFallDistance();
        }
        if (entityData.get(DAMAGE) > 0.0F && tickCount % 200 == 0) {
            entityData.set(DAMAGE, Math.max(0.0F, entityData.get(DAMAGE) - 1.0F));
        }
    }

    private void ram(Player rider, double moved) {
        Vec3 facing = Vec3.directionFromRotation(0.0F, getYRot());
        for (LivingEntity target : level().getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(0.3, 0.0, 0.3).move(facing.scale(0.7)),
                entity -> entity instanceof Enemy && entity.isAlive() && !hasPassenger(entity))) {
            DamageSource source = new DamageSource(level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE)
                    .getHolderOrThrow(DamageTypes.FLY_INTO_WALL), this, rider);
            if (target.hurt(source, (float) (moved * 13.0))) {
                target.knockback(0.5 + moved, -facing.x, -facing.z);
                wear(2.0F);
                if (isRemoved()) {
                    return;
                }
            }
        }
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
        return new ItemStack(ModItems.MOTORCYCLE.get());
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
}
