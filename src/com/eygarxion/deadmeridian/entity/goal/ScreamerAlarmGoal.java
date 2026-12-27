package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.Bandit;
import com.eygarxion.deadmeridian.entity.Screamer;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.world.Disguise;
import com.eygarxion.deadmeridian.world.Hordes;
import com.eygarxion.deadmeridian.world.Noise;
import com.eygarxion.deadmeridian.world.NoiseConfig;
import com.eygarxion.deadmeridian.world.NoiseKind;
import com.eygarxion.deadmeridian.world.Stealth;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;

import java.util.EnumSet;

public class ScreamerAlarmGoal extends Goal {
    private static final double SIGHT = 20.0;
    private static final double SIGHT_SNEAKING = 10.0;
    private static final int ALERT_TICKS = 32;
    private static final int SCREAM_TICKS = 56;
    private static final int HORDE_COOLDOWN = 20 * 40;
    private static final double GIVE_UP = 48.0;

    private final Screamer screamer;
    private LivingEntity target;
    private int ticks;
    private int hordeCooldown;
    private boolean provoked;
    private int scanDelay;

    public ScreamerAlarmGoal(Screamer screamer) {
        this.screamer = screamer;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    public void provoke(LivingEntity attacker) {
        if (screamer.getState() == Screamer.STATE_IDLE) {
            target = attacker;
            provoked = true;
        }
    }

    @Override
    public boolean canUse() {
        if (hordeCooldown > 0) {
            hordeCooldown--;
        }
        if (provoked) {
            return true;
        }
        if (--scanDelay > 0) {
            return false;
        }
        scanDelay = 5;
        target = findWitness();
        return target != null && (hordeCooldown <= 0 || screamer.getRandom().nextInt(10) == 0);
    }

    private LivingEntity findWitness() {
        LivingEntity nearest = null;
        double best = Double.MAX_VALUE;
        for (Player player : screamer.level().players()) {
            if (player.isCreative() || player.isSpectator() || !player.isAlive() || Disguise.fools(screamer, player)) {
                continue;
            }
            double range = (Stealth.low(player) ? SIGHT_SNEAKING : SIGHT) * Disguise.sight(player);
            double distSq = screamer.distanceToSqr(player);
            if (distSq < range * range && distSq < best && screamer.getSensing().hasLineOfSight(player)) {
                best = distSq;
                nearest = player;
            }
        }
        for (Bandit bandit : screamer.level().getEntitiesOfClass(Bandit.class, screamer.getBoundingBox().inflate(SIGHT))) {
            double range = bandit.isCrouching() ? SIGHT_SNEAKING : SIGHT;
            double distSq = screamer.distanceToSqr(bandit);
            if (bandit.isAlive() && distSq < range * range && distSq < best && screamer.getSensing().hasLineOfSight(bandit)) {
                best = distSq;
                nearest = bandit;
            }
        }
        return nearest;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        provoked = false;
        ticks = 0;
        screamer.getNavigation().stop();
        screamer.setState(Screamer.STATE_ALERT);
    }

    @Override
    public boolean canContinueToUse() {
        return screamer.getState() != Screamer.STATE_IDLE;
    }

    @Override
    public void tick() {
        ticks++;
        screamer.getNavigation().stop();
        if (target != null) {
            screamer.getLookControl().setLookAt(target, 30.0F, 30.0F);
        }
        if (screamer.getState() == Screamer.STATE_ALERT && ticks >= ALERT_TICKS) {
            screamer.setState(Screamer.STATE_SCREAM);
            scream();
        } else if (screamer.getState() == Screamer.STATE_SCREAM) {
            if (ticks == 10 && hordeCooldown <= 0 && target != null && screamer.level() instanceof ServerLevel level) {
                Hordes.summon(level, target, 7 + screamer.getRandom().nextInt(2), 12, 24);
                hordeCooldown = HORDE_COOLDOWN;
            }
            if (ticks >= SCREAM_TICKS) {
                if (stillThere()) {
                    scream();
                } else {
                    screamer.setState(Screamer.STATE_IDLE);
                }
            }
        }
    }

    private void scream() {
        ticks = 0;
        screamer.cry();
        screamer.playSound(ModSounds.SCREAMER_SCREAM.get(), 4.0F, 0.95F + screamer.getRandom().nextFloat() * 0.1F);
        if (screamer.level() instanceof ServerLevel level) {
            Noise.emit(level, screamer.position(), NoiseConfig.SCREAMER.get(), null, NoiseKind.SCREAM);
        }
    }

    private boolean stillThere() {
        return target != null && target.isAlive() && !(target instanceof Player player && (player.isCreative() || player.isSpectator()))
                && screamer.distanceToSqr(target) < GIVE_UP * GIVE_UP;
    }

    @Override
    public void stop() {
        screamer.setState(Screamer.STATE_IDLE);
    }
}
