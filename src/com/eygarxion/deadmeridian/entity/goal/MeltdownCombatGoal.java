package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Meltdown;
import com.eygarxion.deadmeridian.entity.projectile.RadSludge;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.RadiationEvents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class MeltdownCombatGoal extends Goal {
    private static final double VENT_RANGE = 6.5;
    private static final int WAVE_TICKS = 8;

    private final Meltdown meltdown;
    private LivingEntity target;
    private int actionTicks;
    private int lobCooldown = 60;
    private int ventCooldown = 120;
    private int attackCooldown;

    public MeltdownCombatGoal(Meltdown meltdown) {
        this.meltdown = meltdown;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        target = meltdown.getTarget();
        return target != null && target.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() || meltdown.getAction() != Meltdown.ACTION_NONE;
    }

    @Override
    public void start() {
        meltdown.setAggressive(true);
    }

    @Override
    public void stop() {
        meltdown.setAction(Meltdown.ACTION_NONE);
        meltdown.setAggressive(false);
        meltdown.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        lobCooldown = Math.max(0, lobCooldown - 1);
        ventCooldown = Math.max(0, ventCooldown - 1);
        attackCooldown = Math.max(0, attackCooldown - 1);
        if (target != null) {
            meltdown.getLookControl().setLookAt(target, 30.0F, 30.0F);
        }
        byte action = meltdown.getAction();
        if (action == Meltdown.ACTION_LOB) {
            meltdown.getNavigation().stop();
            actionTicks++;
            if (actionTicks == (int) (Meltdown.LOB_TICKS * 0.62F) && target != null) {
                lob(target);
            }
            if (actionTicks >= Meltdown.LOB_TICKS) {
                meltdown.setAction(Meltdown.ACTION_NONE);
                lobCooldown = meltdown.enraged() ? 50 : 80;
            }
            return;
        }
        if (action == Meltdown.ACTION_VENT) {
            meltdown.getNavigation().stop();
            actionTicks++;
            int burst = actionTicks - Meltdown.VENT_TICKS / 2;
            if (burst == 0) {
                vent();
            }
            if (burst >= 0 && burst < WAVE_TICKS) {
                wave((burst + 1) * VENT_RANGE / WAVE_TICKS);
            }
            if (actionTicks >= Meltdown.VENT_TICKS) {
                meltdown.setAction(Meltdown.ACTION_NONE);
                ventCooldown = meltdown.enraged() ? 120 : 200;
            }
            return;
        }
        if (target == null) {
            return;
        }
        double distance = meltdown.distanceTo(target);
        boolean sees = meltdown.getSensing().hasLineOfSight(target);
        if (ventCooldown == 0 && distance < VENT_RANGE - 1.0) {
            begin(Meltdown.ACTION_VENT);
            meltdown.playSound(ModSounds.MELTDOWN_VENT.get(), 2.0F, 1.0F);
            return;
        }
        if (distance < 4.3) {
            meltdown.getNavigation().stop();
            if (attackCooldown == 0) {
                meltdown.swing(meltdown.getUsedItemHand());
                meltdown.doHurtTarget(target);
                attackCooldown = 24;
            }
            return;
        }
        if (sees && lobCooldown == 0 && distance > 5.0 && distance < 26.0) {
            begin(Meltdown.ACTION_LOB);
            meltdown.playSound(ModSounds.MELTDOWN_ROAR.get(), 1.8F, 1.0F);
            return;
        }
        if (meltdown.getNavigation().isDone() || meltdown.tickCount % 15 == 0) {
            meltdown.getNavigation().moveTo(target, meltdown.enraged() ? 1.15 : 1.0);
        }
    }

    private void begin(byte action) {
        actionTicks = 0;
        meltdown.getNavigation().stop();
        meltdown.setAction(action);
    }

    private void lob(LivingEntity target) {
        RadSludge sludge = new RadSludge(meltdown.level(), meltdown);
        float yaw = meltdown.yBodyRot * Mth.DEG_TO_RAD;
        Vec3 hand = meltdown.position().add(Math.cos(yaw) * 1.1, 3.4, Math.sin(yaw) * 1.1);
        sludge.setPos(hand.x, hand.y, hand.z);
        Vec3 aim = target.position().add(target.getDeltaMovement().multiply(10.0, 0.0, 10.0));
        double dx = aim.x - hand.x;
        double dz = aim.z - hand.z;
        double flat = Math.sqrt(dx * dx + dz * dz);
        double time = Math.max(14.0, flat / 0.7);
        double dy = aim.y - hand.y + 0.5 * RadSludge.GRAVITY * time * time;
        sludge.shoot(dx, dy, dz, (float) (Math.sqrt(flat * flat + dy * dy) / time), 2.0F);
        meltdown.level().addFreshEntity(sludge);
        meltdown.playSound(ModSounds.MELTDOWN_LOB.get(), 1.6F, 0.9F);
    }

    private void vent() {
        if (!(meltdown.level() instanceof ServerLevel level)) {
            return;
        }
        level.sendParticles(Meltdown.GLOW, meltdown.getX(), meltdown.getY() + 3.0, meltdown.getZ(), 24, 0.5, 0.6, 0.5, 0.04);
        for (LivingEntity hit : level.getEntitiesOfClass(LivingEntity.class, new AABB(meltdown.blockPosition()).inflate(VENT_RANGE),
                e -> e != meltdown && e.isAlive() && !e.getType().is(ModTags.ZOMBIES) && e.distanceToSqr(meltdown) < VENT_RANGE * VENT_RANGE)) {
            hit.hurt(meltdown.damageSources().mobAttack(meltdown), 7.0F);
            Vec3 push = hit.position().subtract(meltdown.position()).multiply(1.0, 0.0, 1.0).normalize();
            hit.knockback(1.6, -push.x, -push.z);
            hit.setDeltaMovement(hit.getDeltaMovement().add(0.0, 0.35, 0.0));
            if (hit instanceof ServerPlayer player) {
                RadiationEvents.surge(player);
            }
        }
    }

    private void wave(double radius) {
        if (!(meltdown.level() instanceof ServerLevel level)) {
            return;
        }
        int points = 20 + (int) (radius * 6.0);
        for (int i = 0; i < points; i++) {
            double angle = i * Math.PI * 2.0 / points;
            double x = meltdown.getX() + Math.cos(angle) * radius;
            double z = meltdown.getZ() + Math.sin(angle) * radius;
            level.sendParticles(Meltdown.GLOW, x, meltdown.getY() + 0.3, z, 1, 0.0, 0.05, 0.0, 0.0);
            if (i % 2 == 0) {
                level.sendParticles(Meltdown.GLOW, x, meltdown.getY() + 1.4, z, 1, 0.0, 0.2, 0.0, 0.0);
            }
        }
    }
}
