package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.compat.Downed;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.eygarxion.deadmeridian.entity.HurledBlock;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

public class AbominationCombatGoal extends Goal {
    private static final int SLAM_TICKS = 18;
    private static final int SLAM_HIT = 9;
    private static final int GRAB_TAKE = 5;
    private static final int GRAB_THROW = 36;
    private static final int GRAB_TICKS = 46;
    private static final int RIP_LIFT = 12;
    private static final int RIP_RELEASE = 30;
    private static final int RIP_TICKS = 38;
    private static final int ROAR_TICKS = 34;
    private static final int QUAKE_TICKS = 40;
    private static final int QUAKE_HIT = 22;
    private static final double QUAKE_REACH = 9.0;
    private static final double RING_SPEED = 0.55;

    private final Abomination brute;
    private LivingEntity target;
    private LivingEntity held;
    private int actionTicks;
    private int attackCooldown;
    private int throwCooldown;
    private int roarCooldown;
    private int stuckTicks;
    private int repathTicks;
    private BlockState ripped;
    private int quakeCooldown = 80;
    private Vec3 ringCenter;
    private double ringRadius;
    private final Set<Integer> ringHits = new HashSet<>();

    public AbominationCombatGoal(Abomination brute) {
        this.brute = brute;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        LivingEntity candidate = brute.getTarget();
        return candidate != null && candidate.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        if (brute.getAction() != Abomination.ACTION_NONE) {
            return true;
        }
        LivingEntity current = brute.getTarget();
        return current != null && current.isAlive();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        target = brute.getTarget();
        brute.setAggressive(true);
        stuckTicks = 0;
        repathTicks = 0;
        if (roarCooldown <= 0) {
            begin(Abomination.ACTION_ROAR);
        }
    }

    @Override
    public void stop() {
        release();
        brute.setAggressive(false);
        brute.setHeldBlock(null);
        brute.setAction(Abomination.ACTION_NONE);
        brute.getNavigation().stop();
    }

    @Override
    public void tick() {
        attackCooldown--;
        throwCooldown--;
        roarCooldown--;
        quakeCooldown--;
        spreadRing();
        LivingEntity current = brute.getTarget();
        if (current != null) {
            target = current;
        }
        if (target == null) {
            return;
        }
        if (brute.getAction() != Abomination.ACTION_NONE) {
            actionTicks++;
            brute.getNavigation().stop();
            brute.getLookControl().setLookAt(target, 20.0F, 20.0F);
            switch (brute.getAction()) {
                case Abomination.ACTION_SLAM -> tickSlam();
                case Abomination.ACTION_GRAB -> tickGrab();
                case Abomination.ACTION_RIP -> tickRip();
                case Abomination.ACTION_QUAKE -> tickQuake();
                default -> {
                    if (actionTicks >= ROAR_TICKS) {
                        finish();
                    }
                }
            }
            return;
        }
        chase();
    }

    private void chase() {
        brute.getLookControl().setLookAt(target, 30.0F, 30.0F);
        double distance = brute.distanceTo(target);
        if (--repathTicks <= 0) {
            repathTicks = 8 + brute.getRandom().nextInt(6);
            Path path = brute.getNavigation().createPath(target, 0);
            brute.getNavigation().moveTo(path, 1.0);
            boolean reachable = path != null && path.canReach();
            boolean above = target.getY() - brute.getY() > 2.5 && distance < 8.0;
            stuckTicks = reachable && !above ? Math.max(0, stuckTicks - 10) : stuckTicks + repathTicks;
        }
        if (brute.enraged() && quakeCooldown <= 0 && distance < 10.0 && brute.onGround() && brute.getRandom().nextInt(12) == 0) {
            begin(Abomination.ACTION_QUAKE);
            return;
        }
        if (distance <= reach() && attackCooldown <= 0) {
            boolean canGrab = !target.isPassenger() && target.getBbHeight() < 2.5F;
            begin(canGrab && brute.getRandom().nextFloat() < 0.2F ? Abomination.ACTION_GRAB : Abomination.ACTION_SLAM);
            return;
        }
        boolean wantsToThrow = stuckTicks > 40 || distance > 12.0 && brute.getRandom().nextInt(60) == 0;
        if (wantsToThrow && throwCooldown <= 0 && distance < 32.0 && brute.getSensing().hasLineOfSight(target)) {
            begin(Abomination.ACTION_RIP);
        }
    }

    private double reach() {
        return brute.getBbWidth() * 0.5 + target.getBbWidth() * 0.5 + 1.8;
    }

    private void begin(byte action) {
        actionTicks = 0;
        brute.setAction(action);
        brute.getNavigation().stop();
        if (action == Abomination.ACTION_ROAR) {
            roarCooldown = 400;
            brute.playSound(ModSounds.ABOMINATION_ROAR.get(), 5.0F, 1.0F);
        } else if (action == Abomination.ACTION_RIP) {
            brute.playSound(ModSounds.ABOMINATION_RIP.get(), 2.0F, 1.0F);
        } else if (action == Abomination.ACTION_QUAKE) {
            brute.playSound(ModSounds.ABOMINATION_ROAR.get(), 4.0F, 0.8F);
        }
    }

    private void finish() {
        brute.setAction(Abomination.ACTION_NONE);
        actionTicks = 0;
    }

    private void tickSlam() {
        if (actionTicks == SLAM_HIT && brute.distanceTo(target) <= reach() + 0.8) {
            brute.doHurtTarget(target);
        }
        if (actionTicks >= SLAM_TICKS) {
            attackCooldown = 14;
            finish();
        }
    }

    private void tickGrab() {
        if (actionTicks == GRAB_TAKE) {
            if (brute.distanceTo(target) > reach() + 1.0) {
                attackCooldown = 10;
                finish();
                return;
            }
            held = target;
            held.hurt(brute.damageSources().mobAttack(brute), 6.0F);
            if (Downed.is(held)) {
                held = null;
            }
            brute.playSound(ModSounds.ABOMINATION_ATTACK.get(), 1.6F, 0.8F);
        }
        if (held != null && actionTicks > GRAB_TAKE && actionTicks < GRAB_THROW) {
            hold(held);
        }
        if (actionTicks == GRAB_THROW && held != null && !Downed.is(held)) {
            fling(held);
        }
        if (actionTicks >= GRAB_TICKS) {
            attackCooldown = 30;
            finish();
        }
    }

    private Vec3 handPosition() {
        float yaw = brute.yBodyRot * Mth.DEG_TO_RAD;
        Vec3 forward = new Vec3(-Mth.sin(yaw), 0.0, Mth.cos(yaw));
        return brute.position().add(forward.scale(1.7)).add(0.0, 2.3, 0.0);
    }

    private void hold(LivingEntity victim) {
        if (!victim.isAlive() || Downed.is(victim)) {
            held = null;
            return;
        }
        Vec3 hand = handPosition().subtract(0.0, victim.getBbHeight() * 0.5, 0.0);
        victim.setDeltaMovement(Vec3.ZERO);
        victim.fallDistance = 0.0F;
        if (victim instanceof ServerPlayer player) {
            player.teleportTo(hand.x, hand.y, hand.z);
        } else {
            victim.setPos(hand.x, hand.y, hand.z);
        }
    }

    private void fling(LivingEntity victim) {
        Vec3 direction = throwDirection(victim);
        victim.setDeltaMovement(direction.x * 2.1, 0.85, direction.z * 2.1);
        victim.hurtMarked = true;
        victim.hasImpulse = true;
        victim.hurt(brute.damageSources().mobAttack(brute), 4.0F);
        brute.playSound(ModSounds.ABOMINATION_ROAR.get(), 2.5F, 1.2F);
        held = null;
    }

    private void release() {
        held = null;
    }

    private Vec3 throwDirection(LivingEntity victim) {
        float yaw = brute.yBodyRot * Mth.DEG_TO_RAD;
        Vec3 forward = new Vec3(-Mth.sin(yaw), 0.0, Mth.cos(yaw));
        Vec3 best = forward;
        int bestDrop = 2;
        for (int i = 0; i < 8; i++) {
            Vec3 candidate = forward.yRot(i * Mth.PI / 4.0F);
            int drop = dropAt(victim.position().add(candidate.scale(7.0)), victim.getBlockY());
            if (drop > bestDrop) {
                bestDrop = drop;
                best = candidate;
            }
        }
        return best;
    }

    private int dropAt(Vec3 spot, int fromY) {
        BlockPos.MutableBlockPos pos = BlockPos.containing(spot.x, fromY, spot.z).mutable();
        int depth = 0;
        while (depth < 40 && brute.level().getBlockState(pos).getCollisionShape(brute.level(), pos).isEmpty()) {
            pos.move(0, -1, 0);
            depth++;
        }
        return depth;
    }

    private void tickRip() {
        if (actionTicks == RIP_LIFT) {
            ripped = pickBlock();
            brute.setHeldBlock(ripped);
        }
        if (actionTicks == RIP_RELEASE) {
            hurl();
        }
        if (actionTicks >= RIP_TICKS) {
            throwCooldown = 140;
            stuckTicks = 0;
            finish();
        }
    }

    private BlockState pickBlock() {
        BlockPos below = brute.blockPosition().below().relative(brute.getDirection(), 2);
        BlockState state = brute.level().getBlockState(below);
        boolean liftable = !state.isAir() && !state.hasBlockEntity() && state.getDestroySpeed(brute.level(), below) >= 0.0F
                && !state.is(BlockTags.WITHER_IMMUNE) && state.getFluidState().isEmpty();
        if (!liftable) {
            return Blocks.COBBLESTONE.defaultBlockState();
        }
        if (brute.level() instanceof ServerLevel level && level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) {
            level.destroyBlock(below, false, brute);
        }
        return state;
    }

    private void hurl() {
        BlockState state = ripped != null ? ripped : Blocks.COBBLESTONE.defaultBlockState();
        brute.setHeldBlock(null);
        ripped = null;
        Vec3 start = brute.position().add(0.0, brute.getBbHeight() + 0.4, 0.0);
        HurledBlock block = new HurledBlock(brute.level(), brute, state);
        block.setPos(start.x, start.y, start.z);
        block.aimAt(target.position().add(0.0, target.getBbHeight() * 0.5, 0.0).add(target.getDeltaMovement().scale(6.0)));
        brute.level().addFreshEntity(block);
        brute.playSound(ModSounds.ABOMINATION_ROAR.get(), 2.0F, 1.4F);
    }

    private void tickQuake() {
        if (actionTicks == QUAKE_HIT) {
            slamGround();
        }
        if (actionTicks >= QUAKE_TICKS) {
            quakeCooldown = 140 + brute.getRandom().nextInt(60);
            attackCooldown = 10;
            finish();
        }
    }

    private void slamGround() {
        float yaw = brute.yBodyRot * Mth.DEG_TO_RAD;
        ringCenter = brute.position().add(-Mth.sin(yaw) * 1.6, 0.0, Mth.cos(yaw) * 1.6);
        ringRadius = 0.5;
        ringHits.clear();
        brute.playSound(ModSounds.ABOMINATION_SHOCKWAVE.get(), 5.0F, 1.0F);
        if (brute.level() instanceof ServerLevel level) {
            BlockState ground = level.getBlockState(BlockPos.containing(ringCenter).below());
            if (!ground.isAir()) {
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), ringCenter.x, ringCenter.y + 0.2, ringCenter.z, 80, 1.0,
                        0.3, 1.0, 0.3);
            }
            level.sendParticles(ParticleTypes.EXPLOSION, ringCenter.x, ringCenter.y + 0.5, ringCenter.z, 2, 0.4, 0.2, 0.4, 0.0);
        }
        for (LivingEntity victim : brute.level().getEntitiesOfClass(LivingEntity.class, new AABB(ringCenter, ringCenter).inflate(2.5, 2.0, 2.5),
                e -> e != brute && e.isAlive())) {
            ringHits.add(victim.getId());
            victim.hurt(brute.damageSources().mobAttack(brute), 16.0F);
            launch(victim, 1.2, 0.8);
        }
    }

    private void spreadRing() {
        if (ringCenter == null) {
            return;
        }
        ringRadius += RING_SPEED;
        if (ringRadius > QUAKE_REACH) {
            ringCenter = null;
            return;
        }
        if (brute.level() instanceof ServerLevel level) {
            int points = (int) (ringRadius * 7);
            for (int i = 0; i < points; i++) {
                double angle = Mth.TWO_PI * i / points;
                double x = ringCenter.x + Math.cos(angle) * ringRadius;
                double z = ringCenter.z + Math.sin(angle) * ringRadius;
                BlockPos below = BlockPos.containing(x, ringCenter.y - 0.5, z);
                BlockState ground = level.getBlockState(below);
                if (!ground.isAir()) {
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), x, below.getY() + 1.1, z, 2, 0.1, 0.05, 0.1, 0.15);
                }
            }
        }
        AABB band = new AABB(ringCenter, ringCenter).inflate(ringRadius + 1.0, 2.5, ringRadius + 1.0);
        for (LivingEntity victim : brute.level().getEntitiesOfClass(LivingEntity.class, band,
                e -> e != brute && e.isAlive() && !ringHits.contains(e.getId()))) {
            double distance = Math.sqrt(victim.distanceToSqr(ringCenter.x, victim.getY(), ringCenter.z));
            if (Math.abs(distance - ringRadius) > 0.8 || Math.abs(victim.getY() - ringCenter.y) > 2.0) {
                continue;
            }
            ringHits.add(victim.getId());
            if (!victim.onGround() || victim instanceof Player player && player.getAbilities().flying) {
                continue;
            }
            float falloff = (float) (1.0 - ringRadius / QUAKE_REACH * 0.5);
            victim.hurt(brute.damageSources().mobAttack(brute), 10.0F * falloff);
            launch(victim, 0.9 * falloff, 0.6);
        }
    }

    private void launch(LivingEntity victim, double strength, double lift) {
        Vec3 away = new Vec3(victim.getX() - ringCenter.x, 0.0, victim.getZ() - ringCenter.z);
        away = away.lengthSqr() < 1.0E-4 ? Vec3.directionFromRotation(0.0F, brute.yBodyRot) : away.normalize();
        victim.setDeltaMovement(away.x * strength, lift, away.z * strength);
        victim.hurtMarked = true;
        victim.hasImpulse = true;
    }
}
