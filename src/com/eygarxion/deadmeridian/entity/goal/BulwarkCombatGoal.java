package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Abomination;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Bulwark;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.EnumSet;

public class BulwarkCombatGoal extends Goal {
    private static final int PUNCH_TICKS = 18;
    private static final int PUNCH_HIT = 8;
    private static final int BASH_TICKS = 18;
    private static final int BASH_HIT = 7;
    private static final int WINDUP = 18;
    private static final int RUN = 34;
    private static final double RUN_SPEED = 0.62;
    private static final int STUN_TICKS = 50;
    private static final int LIFT_TAKE = 6;
    private static final int LIFT_THROW = 32;
    private static final int LIFT_TICKS = 40;
    private static final int ROAR_TICKS = 34;
    private static final double GRAB_RANGE = 2.8;

    private final Bulwark bulwark;
    private LivingEntity target;
    private int actionTicks;
    private int attackCooldown;
    private int chargeCooldown = 60;
    private int throwCooldown = 100;
    private int roarCooldown;
    private int repathTicks;
    private boolean enrageRoared;
    private Vec3 chargeDirection = Vec3.ZERO;
    private Mob fetching;
    private int fetchTicks;
    private Mob carried;
    private Mob thrown;
    private int thrownTicks;
    private int thrownDuration;
    private Vec3 thrownFrom;
    private Vec3 thrownTo;
    private double thrownArc;
    private LivingEntity launched;
    private int launchedTicks;

    public BulwarkCombatGoal(Bulwark bulwark) {
        this.bulwark = bulwark;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        LivingEntity candidate = bulwark.getTarget();
        return candidate != null && candidate.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        if (bulwark.getAction() != Bulwark.ACTION_NONE) {
            return true;
        }
        LivingEntity current = bulwark.getTarget();
        return current != null && current.isAlive();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        target = bulwark.getTarget();
        bulwark.setAggressive(true);
        repathTicks = 0;
        if (roarCooldown <= 0) {
            begin(Bulwark.ACTION_ROAR);
        }
    }

    @Override
    public void stop() {
        drop();
        fetching = null;
        bulwark.setAggressive(false);
        bulwark.setAction(Bulwark.ACTION_NONE);
        bulwark.getNavigation().stop();
    }

    @Override
    public void tick() {
        attackCooldown--;
        chargeCooldown--;
        throwCooldown--;
        roarCooldown--;
        LivingEntity current = bulwark.getTarget();
        if (current != null) {
            target = current;
        }
        followThrown();
        followLaunched();
        if (target == null) {
            return;
        }
        if (bulwark.getAction() != Bulwark.ACTION_NONE) {
            actionTicks++;
            switch (bulwark.getAction()) {
                case Bulwark.ACTION_CHARGE -> tickCharge();
                case Bulwark.ACTION_STUN -> tickStun();
                case Bulwark.ACTION_PUNCH -> tickPunch();
                case Bulwark.ACTION_BASH -> tickBash();
                case Bulwark.ACTION_LIFT -> tickLift();
                default -> tickRoar();
            }
            return;
        }
        if (bulwark.enraged() && !enrageRoared) {
            enrageRoared = true;
            begin(Bulwark.ACTION_ROAR);
            return;
        }
        decide();
    }

    private void decide() {
        double distance = bulwark.distanceTo(target);
        face(target.position(), 30.0F);
        if (fetching != null) {
            fetch();
            return;
        }
        if (distance <= reach() && attackCooldown <= 0) {
            begin(bulwark.guarding() && bulwark.getRandom().nextBoolean() ? Bulwark.ACTION_BASH : Bulwark.ACTION_PUNCH);
            return;
        }
        boolean sees = bulwark.getSensing().hasLineOfSight(target);
        if (chargeCooldown <= 0 && distance > 6.0 && distance < 20.0 && sees && bulwark.onGround() && bulwark.getRandom().nextInt(8) == 0) {
            begin(Bulwark.ACTION_CHARGE);
            return;
        }
        if (throwCooldown <= 0 && distance > 7.0 && distance < 26.0 && sees && bulwark.getRandom().nextInt(15) == 0) {
            fetching = nearestZombie();
            fetchTicks = 0;
            if (fetching == null) {
                throwCooldown = 60;
            }
            return;
        }
        chase(distance);
    }

    private void chase(double distance) {
        if (--repathTicks <= 0) {
            repathTicks = 8 + bulwark.getRandom().nextInt(6);
            bulwark.getNavigation().moveTo(target, bulwark.guarding() ? 0.7 : 1.0);
        }
        if (bulwark.guarding() && distance < 24.0) {
            face(target.position(), 15.0F);
        }
    }

    private void face(Vec3 spot, float maxTurn) {
        bulwark.getLookControl().setLookAt(spot.x, spot.y + 1.0, spot.z, 30.0F, 30.0F);
        double dx = spot.x - bulwark.getX();
        double dz = spot.z - bulwark.getZ();
        if (dx * dx + dz * dz < 1.0E-4) {
            return;
        }
        float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
        float turned = Mth.approachDegrees(bulwark.yBodyRot, yaw, maxTurn);
        bulwark.setYRot(turned);
        bulwark.yBodyRot = turned;
    }

    private double reach() {
        return bulwark.getBbWidth() * 0.5 + target.getBbWidth() * 0.5 + 1.7;
    }

    private void begin(byte action) {
        actionTicks = 0;
        bulwark.setAction(action);
        bulwark.getNavigation().stop();
        if (action == Bulwark.ACTION_ROAR) {
            roarCooldown = 400;
            bulwark.playSound(ModSounds.BULWARK_ROAR.get(), 5.0F, 1.0F);
        } else if (action == Bulwark.ACTION_CHARGE) {
            bulwark.playSound(ModSounds.BULWARK_CHARGE.get(), 3.0F, 1.0F);
            chargeDirection = flatDirection(target.position());
        } else if (action == Bulwark.ACTION_STUN) {
            bulwark.lowerGuard();
        }
    }

    private void finish() {
        bulwark.setAction(Bulwark.ACTION_NONE);
        actionTicks = 0;
    }

    private Vec3 flatDirection(Vec3 spot) {
        Vec3 flat = new Vec3(spot.x - bulwark.getX(), 0.0, spot.z - bulwark.getZ());
        return flat.lengthSqr() < 1.0E-4 ? Vec3.directionFromRotation(0.0F, bulwark.yBodyRot) : flat.normalize();
    }

    private void tickRoar() {
        bulwark.getLookControl().setLookAt(target, 20.0F, 20.0F);
        if (actionTicks >= ROAR_TICKS) {
            finish();
        }
    }

    private void tickPunch() {
        face(target.position(), 20.0F);
        if (actionTicks == PUNCH_HIT && bulwark.distanceTo(target) <= reach() + 0.6) {
            bulwark.doHurtTarget(target);
        }
        if (actionTicks >= PUNCH_TICKS) {
            attackCooldown = 14;
            finish();
        }
    }

    private void tickBash() {
        face(target.position(), 20.0F);
        if (actionTicks == BASH_HIT && bulwark.distanceTo(target) <= reach() + 0.8) {
            target.hurt(bulwark.damageSources().mobAttack(bulwark), 8.0F);
            bulwark.playSound(ModSounds.BULWARK_SLAM.get(), 1.5F, 1.3F);
            shove(target, flatDirection(target.position()), 1.3);
        }
        if (actionTicks >= BASH_TICKS) {
            attackCooldown = 20;
            finish();
        }
    }

    private void tickCharge() {
        if (actionTicks < WINDUP) {
            face(target.position(), 25.0F);
            chargeDirection = flatDirection(target.position());
            if (actionTicks % 6 == 0) {
                dust(bulwark.position(), 8);
            }
            return;
        }
        if (actionTicks >= WINDUP + RUN) {
            chargeCooldown = bulwark.enraged() ? 80 : 140;
            finish();
            return;
        }
        float yaw = (float) (Mth.atan2(chargeDirection.z, chargeDirection.x) * Mth.RAD_TO_DEG) - 90.0F;
        bulwark.setYRot(yaw);
        bulwark.yBodyRot = yaw;
        bulwark.setYHeadRot(yaw);
        bulwark.setDeltaMovement(chargeDirection.x * RUN_SPEED, bulwark.getDeltaMovement().y, chargeDirection.z * RUN_SPEED);
        if (actionTicks % 3 == 0) {
            dust(bulwark.position(), 5);
        }
        AABB sweep = bulwark.getBoundingBox().inflate(0.4).move(chargeDirection.scale(0.6));
        for (LivingEntity hit : bulwark.level().getEntitiesOfClass(LivingEntity.class, sweep, e -> e != bulwark && e.isAlive())) {
            if (hit == target || hit instanceof Player || hit instanceof Bandit) {
                impact(hit);
                chargeCooldown = bulwark.enraged() ? 80 : 140;
                finish();
                return;
            }
            Vec3 aside = new Vec3(-chargeDirection.z, 0.0, chargeDirection.x).scale(bulwark.getRandom().nextBoolean() ? 1.0 : -1.0);
            hit.setDeltaMovement(aside.x * 0.9 + chargeDirection.x * 0.4, 0.35, aside.z * 0.9 + chargeDirection.z * 0.4);
            hit.hurtMarked = true;
        }
        if (bulwark.horizontalCollision && actionTicks > WINDUP + 2) {
            crash();
        }
    }

    private void impact(LivingEntity victim) {
        victim.hurt(bulwark.damageSources().mobAttack(bulwark), 11.0F);
        bulwark.playSound(ModSounds.BULWARK_SLAM.get(), 2.0F, 1.0F);
        shove(victim, chargeDirection, 1.8);
    }

    private void shove(LivingEntity victim, Vec3 direction, double strength) {
        BlockHitResult wall = wallBehind(victim, direction, 1.0 + strength);
        if (wall != null) {
            pin(victim, wall);
            return;
        }
        victim.setDeltaMovement(direction.x * strength, 0.45, direction.z * strength);
        victim.hurtMarked = true;
        victim.hasImpulse = true;
        launched = victim;
        launchedTicks = 14;
    }

    private void followLaunched() {
        if (launched == null) {
            return;
        }
        if (!launched.isAlive() || --launchedTicks <= 0) {
            launched = null;
            return;
        }
        if (launched.horizontalCollision) {
            BlockHitResult wall = wallBehind(launched, new Vec3(launched.getDeltaMovement().x, 0.0, launched.getDeltaMovement().z).normalize(), 1.5);
            if (wall != null) {
                pin(launched, wall);
            }
            launched = null;
        }
    }

    private BlockHitResult wallBehind(LivingEntity victim, Vec3 direction, double range) {
        if (direction.lengthSqr() < 1.0E-4) {
            return null;
        }
        Vec3 start = victim.position().add(0.0, victim.getBbHeight() * 0.5, 0.0);
        Vec3 end = start.add(direction.scale(range + victim.getBbWidth() * 0.5));
        BlockHitResult hit = victim.level().clip(new ClipContext(start, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, victim));
        return hit.getType() == HitResult.Type.BLOCK ? hit : null;
    }

    private void pin(LivingEntity victim, BlockHitResult wall) {
        victim.invulnerableTime = 0;
        victim.hurt(bulwark.damageSources().mobAttack(bulwark), 9.0F);
        victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 3));
        victim.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 80, 0));
        victim.setDeltaMovement(Vec3.ZERO);
        victim.hurtMarked = true;
        bulwark.playSound(ModSounds.BULWARK_SLAM.get(), 2.5F, 0.8F);
        BlockState state = victim.level().getBlockState(wall.getBlockPos());
        if (bulwark.level() instanceof ServerLevel level && !state.isAir()) {
            Vec3 at = wall.getLocation();
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y, at.z, 30, 0.3, 0.6, 0.3, 0.15);
        }
    }

    private void crash() {
        bulwark.playSound(ModSounds.BULWARK_SLAM.get(), 3.0F, 0.7F);
        BlockPos ahead = BlockPos.containing(bulwark.position().add(chargeDirection.scale(bulwark.getBbWidth())).add(0.0, 1.0, 0.0));
        BlockState state = bulwark.level().getBlockState(ahead);
        if (bulwark.level() instanceof ServerLevel level && !state.isAir()) {
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), ahead.getX() + 0.5, ahead.getY() + 0.5, ahead.getZ() + 0.5,
                    40, 0.5, 0.8, 0.5, 0.2);
        }
        bulwark.setDeltaMovement(chargeDirection.scale(-0.3).add(0.0, 0.1, 0.0));
        chargeCooldown = bulwark.enraged() ? 100 : 160;
        begin(Bulwark.ACTION_STUN);
    }

    private void tickStun() {
        bulwark.getNavigation().stop();
        if (actionTicks >= STUN_TICKS) {
            finish();
        }
    }

    private void dust(Vec3 at, int count) {
        BlockState ground = bulwark.level().getBlockState(bulwark.getOnPos());
        if (bulwark.level() instanceof ServerLevel level && !ground.isAir()) {
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), at.x, at.y + 0.1, at.z, count, 0.6, 0.05, 0.6, 0.1);
        }
    }

    private Mob nearestZombie() {
        AABB area = bulwark.getBoundingBox().inflate(10.0, 4.0, 10.0);
        return bulwark.level().getEntitiesOfClass(Mob.class, area, this::throwable).stream()
                .min(Comparator.comparingDouble(bulwark::distanceToSqr)).orElse(null);
    }

    private boolean throwable(Mob mob) {
        return mob.isAlive() && mob != bulwark && !(mob instanceof Bulwark) && !(mob instanceof Abomination) && !mob.isPassenger()
                && mob.getType().is(ModTags.ZOMBIES) && mob.getBbWidth() < 1.3F && mob.getBbHeight() < 2.4F;
    }

    private void fetch() {
        if (!throwable(fetching) || ++fetchTicks > 80) {
            fetching = null;
            throwCooldown = 60;
            return;
        }
        if (bulwark.distanceTo(fetching) <= GRAB_RANGE) {
            begin(Bulwark.ACTION_LIFT);
            return;
        }
        face(fetching.position(), 20.0F);
        if (fetchTicks % 6 == 1) {
            bulwark.getNavigation().moveTo(fetching, 1.15);
        }
    }

    private void tickLift() {
        if (actionTicks < LIFT_TAKE) {
            if (fetching != null) {
                face(fetching.position(), 20.0F);
            }
            return;
        }
        if (actionTicks == LIFT_TAKE) {
            if (fetching == null || !throwable(fetching) || bulwark.distanceTo(fetching) > GRAB_RANGE + 1.0 || !fetching.startRiding(bulwark, true)) {
                fetching = null;
                throwCooldown = 60;
                finish();
                return;
            }
            carried = fetching;
            fetching = null;
            carried.getNavigation().stop();
            bulwark.playSound(ModSounds.BULWARK_THROW.get(), 1.5F, 0.8F);
        }
        face(target.position(), 12.0F);
        if (actionTicks == LIFT_THROW) {
            hurl();
        }
        if (actionTicks >= LIFT_TICKS) {
            throwCooldown = bulwark.enraged() ? 100 : 160;
            finish();
        }
    }

    private void hurl() {
        if (carried == null) {
            return;
        }
        Mob zombie = carried;
        carried = null;
        if (!zombie.isAlive()) {
            return;
        }
        zombie.stopRiding();
        PileUpGoal.release(zombie, 60);
        Vec3 from = bulwark.position().add(0.0, bulwark.getBbHeight() + 0.2, 0.0).add(flatDirection(target.position()).scale(0.8));
        zombie.setPos(from.x, from.y, from.z);
        Vec3 aim = target.position().add(target.getDeltaMovement().multiply(1.0, 0.0, 1.0).scale(4.0));
        double distance = Math.sqrt(Math.pow(aim.x - from.x, 2) + Math.pow(aim.z - from.z, 2));
        thrownFrom = from;
        thrownTo = aim;
        thrownDuration = Mth.clamp((int) Math.round(distance / 0.85), 6, 32);
        thrownArc = 1.5 + distance * 0.15;
        zombie.setOnGround(false);
        zombie.setDeltaMovement(flightPoint(1).subtract(from));
        zombie.hurtMarked = true;
        zombie.hasImpulse = true;
        zombie.setTarget(target);
        thrown = zombie;
        thrownTicks = 0;
        bulwark.playSound(ModSounds.BULWARK_THROW.get(), 2.0F, 1.1F);
    }

    private void followThrown() {
        if (thrown == null) {
            return;
        }
        thrown.fallDistance = 0.0F;
        thrownTicks++;
        boolean blocked = thrownTicks > 2 && (thrown.horizontalCollision || thrown.verticalCollisionBelow);
        if (!thrown.isAlive() || thrownTicks >= thrownDuration || blocked) {
            Vec3 motion = thrown.getDeltaMovement();
            thrown.setDeltaMovement(motion.x * 0.4, Math.min(motion.y, 0.0), motion.z * 0.4);
            thrown.hurtMarked = true;
            thrown = null;
            return;
        }
        thrown.setDeltaMovement(flightPoint(thrownTicks + 1).subtract(thrown.position()));
        thrown.hurtMarked = true;
        for (LivingEntity hit : thrown.level().getEntitiesOfClass(LivingEntity.class, thrown.getBoundingBox().inflate(0.3),
                e -> e != thrown && e != bulwark && e.isAlive() && (e == target || e instanceof Player || e instanceof Bandit))) {
            hit.hurt(bulwark.damageSources().mobAttack(bulwark), 7.0F);
            Vec3 push = new Vec3(thrown.getDeltaMovement().x, 0.0, thrown.getDeltaMovement().z);
            if (push.lengthSqr() > 1.0E-4) {
                hit.knockback(1.2, -push.x, -push.z);
            }
            bulwark.playSound(ModSounds.BULWARK_SLAM.get(), 1.5F, 1.4F);
            thrown.setDeltaMovement(thrown.getDeltaMovement().scale(-0.2));
            thrown = null;
            return;
        }
    }

    private Vec3 flightPoint(int tick) {
        double t = Math.min(1.0, (double) tick / thrownDuration);
        return thrownFrom.lerp(thrownTo, t).add(0.0, 4.0 * thrownArc * t * (1.0 - t), 0.0);
    }

    private void drop() {
        if (carried != null) {
            carried.stopRiding();
            carried.setPos(bulwark.getX(), bulwark.getY(), bulwark.getZ());
            carried.fallDistance = 0.0F;
            PileUpGoal.release(carried, 20);
            carried = null;
        }
    }
}
