package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Runaway;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.story.StoryChallenges;
import com.eygarxion.deadmeridian.world.RaidManager;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class RunawayCombatGoal extends Goal {
    private static final double LEAP_MIN = 7.0;
    private static final double LEAP_MAX = 22.0;
    private static final double LEAP_SPEED = 1.1;

    private final Runaway boss;
    private LivingEntity target;
    private int leapCooldown = 80;
    private int screechCooldown = 200;
    private int attackCooldown;
    private int ticks;
    private boolean landed;
    private boolean hit;
    private Vec3 leapTo;
    private Vec3 leapFrom;
    private int leapTime;
    private double leapArc;

    public RunawayCombatGoal(Runaway boss) {
        this.boss = boss;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        target = boss.getTarget();
        return target != null && target.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() || boss.getAction() != Runaway.ACTION_NONE;
    }

    @Override
    public void start() {
        boss.setAggressive(true);
    }

    @Override
    public void stop() {
        boss.setAction(Runaway.ACTION_NONE);
        boss.setAggressive(false);
        boss.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        leapCooldown = Math.max(0, leapCooldown - 1);
        screechCooldown = Math.max(0, screechCooldown - 1);
        attackCooldown = Math.max(0, attackCooldown - 1);
        switch (boss.getAction()) {
            case Runaway.ACTION_CROUCH -> crouch();
            case Runaway.ACTION_LEAP -> leap();
            case Runaway.ACTION_SCREECH -> screech();
            case Runaway.ACTION_PIN -> pin();
            default -> decide();
        }
    }

    private void decide() {
        if (target == null) {
            return;
        }
        boss.getLookControl().setLookAt(target, 30.0F, 30.0F);
        double distance = boss.distanceTo(target);
        boolean sees = boss.getSensing().hasLineOfSight(target);
        if (boss.enraged() && screechCooldown == 0 && sees) {
            ticks = 0;
            boss.getNavigation().stop();
            boss.setAction(Runaway.ACTION_SCREECH);
            boss.playSound(ModSounds.RUNAWAY_SCREECH.get(), 2.6F, 1.0F);
            return;
        }
        if (distance < 4.0) {
            boss.getNavigation().stop();
            if (attackCooldown == 0) {
                boss.swing(boss.getUsedItemHand());
                boss.doHurtTarget(target);
                attackCooldown = boss.enraged() ? 11 : 16;
            }
            return;
        }
        boolean above = boss.getY() - target.getY() > 3.0;
        if (sees && leapCooldown == 0 && distance > LEAP_MIN && (distance < LEAP_MAX || above && distance < LEAP_MAX + 6.0)) {
            ticks = 0;
            boss.getNavigation().stop();
            boss.setAction(Runaway.ACTION_CROUCH);
            return;
        }
        if (boss.getNavigation().isDone() || boss.tickCount % 10 == 0) {
            boss.getNavigation().moveTo(target, boss.enraged() ? 1.4 : 1.25);
        }
    }

    private void crouch() {
        boss.getNavigation().stop();
        boss.setDeltaMovement(boss.getDeltaMovement().multiply(0.0, 1.0, 0.0));
        if (target != null) {
            boss.getLookControl().setLookAt(target, 60.0F, 60.0F);
            leapTo = target.position().add(target.getDeltaMovement().multiply(5.0, 0.0, 5.0));
        }
        if (++ticks >= Runaway.CROUCH_TICKS && leapTo != null) {
            leapFrom = boss.position();
            double flat = Math.sqrt((leapTo.x - leapFrom.x) * (leapTo.x - leapFrom.x) + (leapTo.z - leapFrom.z) * (leapTo.z - leapFrom.z));
            leapTime = (int) Math.max(8, Math.min(24, flat / LEAP_SPEED));
            leapArc = 1.2 + flat * 0.12;
            boss.setOnGround(false);
            boss.setDeltaMovement(flight(1).subtract(leapFrom));
            boss.hasImpulse = true;
            ticks = 0;
            landed = false;
            hit = false;
            boss.setAction(Runaway.ACTION_LEAP);
            boss.playSound(ModSounds.RUNAWAY_LEAP.get(), 1.6F, 1.0F);
        }
    }

    private void leap() {
        ticks++;
        if (!hit && target != null && boss.getBoundingBox().inflate(0.6).intersects(target.getBoundingBox())) {
            hit = true;
            float fall = (float) Math.max(0.0, boss.fallDistance);
            target.hurt(boss.damageSources().mobAttack(boss), (boss.enraged() ? 13.0F : 10.0F) + Math.min(10.0F, fall * 0.8F));
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, Runaway.PIN_TICKS + 10, 4, false, false));
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, Runaway.PIN_TICKS + 10, 1, false, false));
            if (!RaidManager.raidBoss(boss)) {
                StoryChallenges.pounced(target);
            }
            boss.playSound(ModSounds.RUNAWAY_ATTACK.get(), 1.8F, 0.8F);
            boss.setDeltaMovement(Vec3.ZERO);
            ticks = 0;
            boss.setAction(Runaway.ACTION_PIN);
            return;
        }
        boss.fallDistance = 0.0F;
        if (ticks >= leapTime || ticks > 3 && (boss.horizontalCollision || boss.onGround() || boss.verticalCollision)) {
            landed = true;
            Vec3 motion = boss.getDeltaMovement();
            boss.setDeltaMovement(motion.x * 0.3, Math.min(motion.y, 0.0), motion.z * 0.3);
        } else {
            boss.setDeltaMovement(flight(ticks + 1).subtract(boss.position()));
            boss.hasImpulse = true;
            Vec3 ahead = flight(ticks + 2);
            float yaw = (float) Math.toDegrees(Math.atan2(ahead.z - boss.getZ(), ahead.x - boss.getX())) - 90.0F;
            boss.setYRot(yaw);
            boss.setYBodyRot(yaw);
            boss.setYHeadRot(yaw);
        }
        if (landed || ticks > 40) {
            boss.setAction(Runaway.ACTION_NONE);
            leapCooldown = boss.enraged() ? 60 : 100;
        }
    }

    private Vec3 flight(int tick) {
        double t = Math.min(1.0, (double) tick / leapTime);
        return leapFrom.lerp(leapTo, t).add(0.0, 4.0 * leapArc * t * (1.0 - t), 0.0);
    }

    private void pin() {
        ticks++;
        if (target == null || !target.isAlive() || boss.distanceTo(target) > 4.5) {
            boss.setAction(Runaway.ACTION_NONE);
            leapCooldown = 80;
            return;
        }
        boss.getNavigation().stop();
        boss.getLookControl().setLookAt(target, 60.0F, 60.0F);
        if (ticks % 8 == 0) {
            boss.swing(boss.getUsedItemHand());
            target.hurt(boss.damageSources().mobAttack(boss), 3.0F);
        }
        if (ticks >= Runaway.PIN_TICKS || boss.hurtTime > 0 && ticks > 10) {
            boss.setAction(Runaway.ACTION_NONE);
            leapCooldown = boss.enraged() ? 70 : 110;
        }
    }

    private void screech() {
        ticks++;
        boss.getNavigation().stop();
        if (ticks == 12 && boss.level() instanceof ServerLevel level) {
            for (int i = 0; i < 3; i++) {
                Mob runner = ModEntities.RUNNER.get().create(level);
                if (runner == null) {
                    continue;
                }
                BlockPos pos = boss.blockPosition().offset(boss.getRandom().nextInt(13) - 6, 0, boss.getRandom().nextInt(13) - 6);
                BlockPos ground = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, pos);
                runner.moveTo(ground.getX() + 0.5, ground.getY(), ground.getZ() + 0.5, boss.getRandom().nextFloat() * 360.0F, 0.0F);
                runner.finalizeSpawn(level, level.getCurrentDifficultyAt(ground), MobSpawnType.REINFORCEMENT, null);
                runner.setTarget(target);
                level.addFreshEntity(runner);
            }
        }
        if (ticks >= Runaway.SCREECH_TICKS) {
            boss.setAction(Runaway.ACTION_NONE);
            screechCooldown = 600;
        }
    }
}
