package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Drifter;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class DrifterCombatGoal extends Goal {
    private static final double GRAVITY = 0.08;
    private static final double DASH_SPEED = 1.05;
    private static final int DASH_TICKS = 16;
    private static final int CLING_TICKS = 12;
    private static final int FLURRY_WINDUP = 8;
    private static final int FLURRY_INTERVAL = 3;
    private static final int FLURRY_HITS = 8;
    private static final float FLURRY_DAMAGE = 3.0F;
    private static final double FLURRY_RANGE = 4.5;

    private final Drifter drifter;
    private LivingEntity target;
    private int actionTicks;
    private int dashCooldown = 60;
    private int leapCooldown = 100;
    private int attackCooldown;
    private int flurryCooldown = 80;
    private int screamCooldown = 120;
    private int flurryHits;
    private int hops;
    private Vec3 dashDir;
    private Vec3 leapTo;
    private boolean leapToWall;
    private boolean hitThisAction;
    private boolean airborne;

    public DrifterCombatGoal(Drifter drifter) {
        this.drifter = drifter;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        target = drifter.getTarget();
        return target != null && target.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() || drifter.getAction() != Drifter.ACTION_NONE;
    }

    @Override
    public void start() {
        drifter.setAggressive(true);
    }

    @Override
    public void stop() {
        drifter.setNoGravity(false);
        drifter.setAction(Drifter.ACTION_NONE);
        drifter.setAggressive(false);
        drifter.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (dashCooldown > 0) {
            dashCooldown--;
        }
        if (leapCooldown > 0) {
            leapCooldown--;
        }
        if (attackCooldown > 0) {
            attackCooldown--;
        }
        if (flurryCooldown > 0) {
            flurryCooldown--;
        }
        if (screamCooldown > 0) {
            screamCooldown--;
        }
        switch (drifter.getAction()) {
            case Drifter.ACTION_DASH -> tickDash();
            case Drifter.ACTION_CROUCH -> tickCrouch();
            case Drifter.ACTION_LEAP -> tickLeap();
            case Drifter.ACTION_CLING -> tickCling();
            case Drifter.ACTION_SCREAM -> tickScream();
            case Drifter.ACTION_FLURRY -> tickFlurry();
            default -> decide();
        }
    }

    private void decide() {
        if (target == null) {
            return;
        }
        drifter.getLookControl().setLookAt(target, 30.0F, 30.0F);
        double distance = drifter.distanceTo(target);
        boolean sees = drifter.getSensing().hasLineOfSight(target);
        boolean rage = drifter.enraged();
        if (distance < FLURRY_RANGE && flurryCooldown == 0) {
            beginFlurry();
            return;
        }
        if (distance < 3.8) {
            drifter.getNavigation().stop();
            if (attackCooldown == 0) {
                drifter.swing(drifter.getUsedItemHand());
                drifter.doHurtTarget(target);
                attackCooldown = rage ? 12 : 18;
            }
            return;
        }
        if (sees && leapCooldown == 0 && distance > 5.0 && distance < 22.0) {
            Vec3 wall = drifter.getRandom().nextFloat() < 0.55F ? wallNear() : null;
            hops = 0;
            if (wall != null) {
                beginCrouch(wall, true);
                return;
            }
            leapCooldown = 40;
        }
        if (sees && dashCooldown == 0 && distance > 6.0 && distance < 26.0 && Math.abs(target.getY() - drifter.getY()) < 3.0) {
            Vec3 flat = new Vec3(target.getX() - drifter.getX(), 0.0, target.getZ() - drifter.getZ()).normalize();
            dashDir = flat;
            actionTicks = 0;
            hitThisAction = false;
            drifter.getNavigation().stop();
            drifter.setAction(Drifter.ACTION_DASH);
            drifter.playSound(ModSounds.DRIFTER_SHRIEK.get(), 1.6F, 1.1F + drifter.getRandom().nextFloat() * 0.15F);
            return;
        }
        if (drifter.getNavigation().isDone() || drifter.tickCount % 10 == 0) {
            drifter.getNavigation().moveTo(target, rage ? 1.35 : 1.2);
        }
    }

    private void tickDash() {
        actionTicks++;
        float yaw = (float) Math.toDegrees(Math.atan2(dashDir.z, dashDir.x)) - 90.0F;
        drifter.setYRot(yaw);
        drifter.setYBodyRot(yaw);
        drifter.setYHeadRot(yaw);
        drifter.setDeltaMovement(dashDir.x * DASH_SPEED, drifter.getDeltaMovement().y, dashDir.z * DASH_SPEED);
        if (drifter.level() instanceof ServerLevel level && actionTicks % 2 == 0) {
            BlockPos under = drifter.blockPosition().below();
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(under)), drifter.getX(), drifter.getY() + 0.1,
                    drifter.getZ(), 4, 0.3, 0.05, 0.3, 0.1);
        }
        if (!hitThisAction) {
            for (LivingEntity hit : drifter.level().getEntitiesOfClass(LivingEntity.class, drifter.getBoundingBox().inflate(0.6),
                    e -> e != drifter && e.isAlive() && (e == target || e instanceof Player))) {
                hit.hurt(drifter.damageSources().mobAttack(drifter), drifter.enraged() ? 12.0F : 9.0F);
                hit.knockback(1.4, -dashDir.x, -dashDir.z);
                hitThisAction = true;
                drifter.playSound(ModSounds.DRIFTER_ATTACK.get(), 1.6F, 0.8F);
            }
        }
        if (drifter.horizontalCollision && actionTicks > 2 || actionTicks >= DASH_TICKS) {
            drifter.setAction(Drifter.ACTION_NONE);
            dashCooldown = drifter.enraged() ? 50 : 80;
        }
    }

    private void beginCrouch(Vec3 to, boolean toWall) {
        leapTo = to;
        leapToWall = toWall;
        actionTicks = 0;
        drifter.getNavigation().stop();
        drifter.setAction(Drifter.ACTION_CROUCH);
    }

    private void tickCrouch() {
        drifter.getNavigation().stop();
        drifter.setDeltaMovement(drifter.getDeltaMovement().multiply(0.0, 1.0, 0.0));
        face(leapTo);
        if (++actionTicks >= Drifter.CROUCH_TICKS) {
            launch(leapTo);
        }
    }

    private void launch(Vec3 to) {
        Vec3 from = drifter.position();
        double flat = Math.sqrt((to.x - from.x) * (to.x - from.x) + (to.z - from.z) * (to.z - from.z));
        int time = (int) Math.max(10, Math.min(26, flat / 0.75));
        double vy = (to.y - from.y) / time + 0.5 * GRAVITY * time + 0.1;
        drifter.setNoGravity(false);
        drifter.setDeltaMovement((to.x - from.x) / time, vy, (to.z - from.z) / time);
        drifter.hasImpulse = true;
        actionTicks = 0;
        airborne = false;
        hitThisAction = false;
        drifter.setAction(Drifter.ACTION_LEAP);
        drifter.playSound(ModSounds.DRIFTER_LEAP.get(), 1.4F, 1.0F);
    }

    private void tickLeap() {
        actionTicks++;
        if (!drifter.onGround()) {
            airborne = true;
        }
        Vec3 motion = drifter.getDeltaMovement();
        if (motion.horizontalDistanceSqr() > 1.0E-4) {
            face(drifter.position().add(motion));
        }
        if (leapToWall && airborne && !drifter.onGround() && actionTicks > 3
                && (drifter.horizontalCollision || drifter.position().distanceToSqr(leapTo) < 1.5)) {
            beginCling();
            return;
        }
        if (airborne && drifter.onGround() || actionTicks > 40) {
            drifter.setAction(Drifter.ACTION_NONE);
            leapCooldown = drifter.enraged() ? 70 : 110;
        }
    }

    private void beginCling() {
        actionTicks = 0;
        drifter.setNoGravity(true);
        drifter.setDeltaMovement(Vec3.ZERO);
        drifter.setAction(Drifter.ACTION_CLING);
        drifter.playSound(ModSounds.DRIFTER_CLING.get(), 1.2F, 1.0F);
    }

    private void tickCling() {
        drifter.setDeltaMovement(Vec3.ZERO);
        if (target != null) {
            face(target.position());
        }
        if (++actionTicks < CLING_TICKS) {
            return;
        }
        drifter.setNoGravity(false);
        hops++;
        Vec3 wall = hops < 3 && drifter.getRandom().nextFloat() < 0.45F ? wallNear() : null;
        if (wall != null) {
            leapTo = wall;
            leapToWall = true;
            launch(wall);
        } else if (target != null) {
            Vec3 away = drifter.position().subtract(target.position()).multiply(1.0, 0.0, 1.0);
            leapTo = target.position().add(away.lengthSqr() > 1.0E-4 ? away.normalize().scale(3.0) : Vec3.ZERO);
            leapToWall = false;
            launch(leapTo);
        } else {
            drifter.setAction(Drifter.ACTION_NONE);
        }
    }

    private void beginFlurry() {
        actionTicks = 0;
        flurryHits = 0;
        drifter.getNavigation().stop();
        drifter.setAction(Drifter.ACTION_FLURRY);
        drifter.playSound(ModSounds.DRIFTER_SHRIEK.get(), 1.6F, 1.25F);
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, FLURRY_WINDUP + FLURRY_INTERVAL * FLURRY_HITS, 3));
    }

    private void tickFlurry() {
        actionTicks++;
        if (target == null || !target.isAlive() || drifter.distanceTo(target) > FLURRY_RANGE + 1.5) {
            endFlurry(false);
            return;
        }
        face(target.position());
        double distance = drifter.distanceTo(target);
        if (distance > 2.6) {
            if (actionTicks % 4 == 1) {
                drifter.getNavigation().moveTo(target, 1.0);
            }
        } else {
            drifter.getNavigation().stop();
        }
        int since = actionTicks - FLURRY_WINDUP;
        if (since >= 0 && since % FLURRY_INTERVAL == 0 && flurryHits < FLURRY_HITS) {
            flurryHits++;
            if (distance <= FLURRY_RANGE) {
                target.invulnerableTime = 0;
                target.hurt(drifter.damageSources().mobAttack(drifter), FLURRY_DAMAGE);
                drifter.playSound(ModSounds.DRIFTER_ATTACK.get(), 1.2F, 1.1F + drifter.getRandom().nextFloat() * 0.3F);
            }
        }
        if (actionTicks >= Drifter.FLURRY_TICKS) {
            endFlurry(true);
        }
    }

    private void endFlurry(boolean finished) {
        flurryCooldown = drifter.enraged() ? 110 : 160;
        attackCooldown = 20;
        if (finished && screamCooldown == 0 && target != null && drifter.distanceTo(target) < 5.0) {
            screamCooldown = 220;
            beginScream();
        } else {
            drifter.setAction(Drifter.ACTION_NONE);
        }
    }

    private void beginScream() {
        actionTicks = 0;
        drifter.getNavigation().stop();
        drifter.setAction(Drifter.ACTION_SCREAM);
        drifter.playSound(ModSounds.DRIFTER_SCREAM.get(), 3.0F, 1.0F);
        if (drifter.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.SONIC_BOOM, drifter.getX(), drifter.getY() + 2.6, drifter.getZ(), 1, 0.0, 0.0, 0.0, 0.0);
            for (LivingEntity near : level.getEntitiesOfClass(LivingEntity.class, new AABB(drifter.blockPosition()).inflate(4.0),
                    e -> e != drifter && e.isAlive() && !e.getType().is(ModTags.ZOMBIES))) {
                near.hurt(drifter.damageSources().mobAttack(drifter), 6.0F);
                Vec3 push = near.position().subtract(drifter.position()).multiply(1.0, 0.0, 1.0).normalize();
                near.knockback(1.0, -push.x, -push.z);
            }
            for (Player player : level.getEntitiesOfClass(Player.class, new AABB(drifter.blockPosition()).inflate(12.0))) {
                player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 140, 0));
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 70, 1));
                player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 80, 0));
            }
        }
    }

    private void tickScream() {
        drifter.getNavigation().stop();
        if (target != null) {
            face(target.position());
        }
        if (++actionTicks >= Drifter.SCREAM_TICKS) {
            drifter.setAction(Drifter.ACTION_NONE);
            leapCooldown = drifter.enraged() ? 80 : 130;
            dashCooldown = Math.max(dashCooldown, 30);
        }
    }

    private Vec3 wallNear() {
        Vec3 best = null;
        double bestScore = -1.0;
        BlockPos base = drifter.blockPosition();
        for (int attempt = 0; attempt < 16; attempt++) {
            Direction dir = Direction.Plane.HORIZONTAL.getRandomDirection(drifter.getRandom());
            int reach = 3 + drifter.getRandom().nextInt(8);
            int side = drifter.getRandom().nextInt(9) - 4;
            BlockPos column = base.relative(dir, reach).relative(dir.getClockWise(), side);
            for (int up = 2; up <= 5; up++) {
                BlockPos at = column.above(up);
                BlockPos face = at.relative(dir.getOpposite());
                if (drifter.level().getBlockState(at).isFaceSturdy(drifter.level(), at, dir.getOpposite())
                        && drifter.level().getBlockState(face).getCollisionShape(drifter.level(), face).isEmpty()
                        && drifter.level().getBlockState(face.above()).getCollisionShape(drifter.level(), face.above()).isEmpty()) {
                    Vec3 spot = Vec3.atBottomCenterOf(face);
                    double score = up + (target != null ? -Math.abs(spot.distanceTo(target.position()) - 7.0) * 0.3 : 0.0);
                    if (score > bestScore) {
                        bestScore = score;
                        best = spot.add(dir.getStepX() * 0.3, 0.0, dir.getStepZ() * 0.3);
                    }
                    break;
                }
            }
        }
        return best;
    }

    private void face(Vec3 at) {
        float yaw = (float) Math.toDegrees(Math.atan2(at.z - drifter.getZ(), at.x - drifter.getX())) - 90.0F;
        drifter.setYRot(yaw);
        drifter.setYBodyRot(yaw);
        drifter.setYHeadRot(yaw);
    }
}
