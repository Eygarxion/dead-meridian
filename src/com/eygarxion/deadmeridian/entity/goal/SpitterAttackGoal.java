package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Spitter;
import com.eygarxion.deadmeridian.entity.projectile.AcidSpit;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.phys.Vec3;
import java.util.EnumSet;


public class SpitterAttackGoal extends Goal {
    private static final double SPIT_RANGE = 16.0;
    private static final double KEEP_FAR = 12.0;
    private static final double KEEP_NEAR = 6.0;
    private static final double MELEE = 2.2;
    private static final float SPEED = 1.25F;

    private final Spitter spitter;
    private LivingEntity target;
    private int cooldown;
    private int stateTicks;
    private int repath;
    private int meleeCooldown;
    private int seen;

    public SpitterAttackGoal(Spitter spitter) {
        this.spitter = spitter;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        target = spitter.getTarget();
        return target != null && target.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() || spitter.getState() != Spitter.STATE_IDLE;
    }

    @Override
    public void start() {
        cooldown = 20 + spitter.getRandom().nextInt(20);
        seen = 0;
        spitter.setAggressive(true);
    }

    @Override
    public void stop() {
        spitter.setState(Spitter.STATE_IDLE);
        spitter.setAggressive(false);
        spitter.getNavigation().stop();
        target = null;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        byte state = spitter.getState();
        if (target != null) {
            spitter.getLookControl().setLookAt(target, 30.0F, 30.0F);
        }
        if (state == Spitter.STATE_CHARGE) {
            spitter.getNavigation().stop();
            if (++stateTicks >= Spitter.CHARGE_TICKS) {
                spitter.setState(Spitter.STATE_SPIT);
                stateTicks = 0;
            }
            return;
        }
        if (state == Spitter.STATE_SPIT) {
            spitter.getNavigation().stop();
            if (++stateTicks == Spitter.RELEASE_TICK && target != null && target.isAlive()) {
                spit(target);
            }
            if (stateTicks >= Spitter.SPIT_TICKS) {
                spitter.setState(Spitter.STATE_IDLE);
                cooldown = 60 + spitter.getRandom().nextInt(40);
            }
            return;
        }
        if (target == null) {
            return;
        }
        double distance = spitter.distanceTo(target);
        boolean sees = spitter.getSensing().hasLineOfSight(target);
        seen = sees ? seen + 1 : 0;
        if (cooldown > 0) {
            cooldown--;
        }
        if (meleeCooldown > 0) {
            meleeCooldown--;
        }
        if (distance < MELEE + target.getBbWidth() * 0.5) {
            spitter.getNavigation().stop();
            if (meleeCooldown == 0) {
                spitter.swing(spitter.getUsedItemHand());
                spitter.doHurtTarget(target);
                meleeCooldown = 24;
            }
            return;
        }
        if (sees && seen > 8 && cooldown == 0 && distance <= SPIT_RANGE && distance > 3.0) {
            spitter.setState(Spitter.STATE_CHARGE);
            stateTicks = 0;
            spitter.playSound(ModSounds.SPITTER_CHARGE.get(), 1.2F, 0.95F + spitter.getRandom().nextFloat() * 0.1F);
            return;
        }
        if (--repath > 0) {
            return;
        }
        repath = 10;
        if (!sees || distance > KEEP_FAR) {
            spitter.getNavigation().moveTo(target, 1.0);
        } else if (distance < KEEP_NEAR && cooldown > 20) {
            Vec3 away = LandRandomPos.getPosAway(spitter, 8, 4, target.position());
            if (away != null) {
                spitter.getNavigation().moveTo(away.x, away.y, away.z, 1.1);
            }
        } else {
            spitter.getNavigation().stop();
        }
    }

    private void spit(LivingEntity target) {
        AcidSpit glob = new AcidSpit(spitter.level(), spitter);
        Vec3 mouth = spitter.getEyePosition().add(spitter.getLookAngle().scale(0.6)).subtract(0.0, 0.25, 0.0);
        glob.setPos(mouth.x, mouth.y, mouth.z);
        Vec3 aim = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
        double time = aim.subtract(mouth).horizontalDistance() / SPEED;
        aim = aim.add(target.getDeltaMovement().multiply(1.0, 0.0, 1.0).scale(time * 0.8));
        double dx = aim.x - mouth.x;
        double dz = aim.z - mouth.z;
        double flat = Math.sqrt(dx * dx + dz * dz);
        time = flat / SPEED;
        double dy = aim.y - mouth.y + 0.5 * 0.045 * time * time;
        glob.shoot(dx, dy, dz, (float) Math.sqrt(flat * flat + dy * dy) / (float) time, 1.5F);
        spitter.level().addFreshEntity(glob);
        spitter.playSound(ModSounds.SPITTER_SPIT.get(), 1.3F, 0.9F + spitter.getRandom().nextFloat() * 0.2F);
    }
}
