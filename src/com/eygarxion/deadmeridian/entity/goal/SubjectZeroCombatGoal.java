package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.SubjectZero;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.EnumSet;
import java.util.List;
import java.util.function.Supplier;

public class SubjectZeroCombatGoal extends Goal {
    private static final DustParticleOptions PSY = new DustParticleOptions(new Vector3f(0.35F, 0.8F, 1.0F), 1.6F);

    private final SubjectZero boss;
    private LivingEntity target;
    private int pulseCooldown = 140;
    private int blinkCooldown = 80;
    private int attackCooldown;
    private int ticks;
    private Vec3 blinkTo;

    public SubjectZeroCombatGoal(SubjectZero boss) {
        this.boss = boss;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        target = boss.getTarget();
        return target != null && target.isAlive();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() || boss.getAction() != SubjectZero.ACTION_NONE;
    }

    @Override
    public void start() {
        boss.setAggressive(true);
    }

    @Override
    public void stop() {
        boss.setAction(SubjectZero.ACTION_NONE);
        boss.setAggressive(false);
        boss.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        pulseCooldown = Math.max(0, pulseCooldown - 1);
        blinkCooldown = Math.max(0, blinkCooldown - 1);
        attackCooldown = Math.max(0, attackCooldown - 1);
        switch (boss.getAction()) {
            case SubjectZero.ACTION_PULSE -> pulse();
            case SubjectZero.ACTION_BLINK -> blink();
            case SubjectZero.ACTION_LAUGH -> laugh();
            default -> decide();
        }
    }

    private void begin(byte action) {
        ticks = 0;
        boss.getNavigation().stop();
        boss.setAction(action);
    }

    private void decide() {
        if (target == null) {
            return;
        }
        boss.getLookControl().setLookAt(target, 30.0F, 30.0F);
        double distance = boss.distanceTo(target);
        if (boss.nextHorde()) {
            begin(SubjectZero.ACTION_LAUGH);
            boss.playSound(ModSounds.SUBJECT_ZERO_LAUGH.get(), 2.4F, 1.0F);
            return;
        }
        if (pulseCooldown == 0 && distance < 12.0) {
            begin(SubjectZero.ACTION_PULSE);
            boss.playSound(ModSounds.SUBJECT_ZERO_PULSE.get(), 2.6F, 1.0F);
            return;
        }
        if (blinkCooldown == 0 && (distance > 8.0 || boss.hurtTime > 0 && distance < 3.0)) {
            Vec3 behind = target.position().add(target.getLookAngle().multiply(-1.0, 0.0, -1.0).normalize().scale(2.5));
            blinkTo = distance > 8.0 ? behind : boss.position().add(boss.position().subtract(target.position()).normalize().scale(7.0));
            begin(SubjectZero.ACTION_BLINK);
            return;
        }
        if (distance < 4.0) {
            boss.getNavigation().stop();
            if (attackCooldown == 0) {
                boss.swing(boss.getUsedItemHand());
                boss.doHurtTarget(target);
                attackCooldown = boss.enraged() ? 14 : 20;
            }
            return;
        }
        if (boss.getNavigation().isDone() || boss.tickCount % 10 == 0) {
            boss.getNavigation().moveTo(target, boss.enraged() ? 1.3 : 1.15);
        }
    }

    private void pulse() {
        ticks++;
        if (ticks == 16 && boss.level() instanceof ServerLevel level) {
            for (int i = 0; i < 48; i++) {
                double angle = i * Math.PI * 2.0 / 48.0;
                level.sendParticles(PSY, boss.getX() + Math.cos(angle) * 3.0, boss.getY() + 1.2, boss.getZ() + Math.sin(angle) * 3.0, 2, 0.3, 0.3,
                        0.3, 0.0);
            }
            level.sendParticles(ParticleTypes.SONIC_BOOM, boss.getX(), boss.getY() + 1.6, boss.getZ(), 1, 0.0, 0.0, 0.0, 0.0);
            for (Player player : level.getEntitiesOfClass(Player.class, boss.getBoundingBox().inflate(12.0),
                    p -> p.isAlive() && !p.isSpectator() && !p.isCreative())) {
                player.hurt(boss.damageSources().indirectMagic(boss, boss), boss.enraged() ? 8.0F : 6.0F);
                player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 140, 0, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 120, 0, false, false));
                Vec3 push = player.position().subtract(boss.position()).normalize();
                player.push(push.x * 1.1, 0.35, push.z * 1.1);
                player.hurtMarked = true;
            }
            for (Mob mob : level.getEntitiesOfClass(Mob.class, boss.getBoundingBox().inflate(40.0),
                    m -> m != boss && m.getType().is(ModTags.ZOMBIES))) {
                if (target != null) {
                    mob.setTarget(target);
                }
            }
        }
        if (ticks >= SubjectZero.PULSE_TICKS) {
            boss.setAction(SubjectZero.ACTION_NONE);
            pulseCooldown = boss.enraged() ? 150 : 220;
        }
    }

    private void blink() {
        ticks++;
        if (ticks == 6 && blinkTo != null && boss.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.REVERSE_PORTAL, boss.getX(), boss.getY() + 1.0, boss.getZ(), 40, 0.4, 0.9, 0.4, 0.05);
            Vec3 spot = Footing.find(level, boss.getType(), blinkTo.x, boss.getY(), blinkTo.z, 5);
            if (spot != null) {
                boss.teleportTo(spot.x, spot.y, spot.z);
            }
            boss.playSound(ModSounds.SUBJECT_ZERO_BLINK.get(), 2.0F, 1.0F);
            level.sendParticles(ParticleTypes.REVERSE_PORTAL, boss.getX(), boss.getY() + 1.0, boss.getZ(), 40, 0.4, 0.9, 0.4, 0.05);
        }
        if (ticks >= SubjectZero.BLINK_TICKS) {
            boss.setAction(SubjectZero.ACTION_NONE);
            blinkCooldown = boss.enraged() ? 70 : 120;
        }
    }

    private void laugh() {
        ticks++;
        if (ticks == 20 && boss.level() instanceof ServerLevel level) {
            List<Supplier<? extends EntityType<? extends Mob>>> pool = List.of(ModEntities.RUNNER, ModEntities.PROWLER, ModEntities.SWOLLEN,
                    ModEntities.BLIND, ModEntities.TURNED);
            for (int i = 0; i < 6; i++) {
                Mob mob = pool.get(boss.getRandom().nextInt(pool.size())).get().create(level);
                if (mob == null) {
                    continue;
                }
                BlockPos pos = boss.blockPosition().offset(boss.getRandom().nextInt(21) - 10, 0, boss.getRandom().nextInt(21) - 10);
                Vec3 spot = Footing.find(level, mob.getType(), pos.getX() + 0.5, boss.getY(), pos.getZ() + 0.5, 5);
                if (spot == null) {
                    spot = boss.position();
                }
                mob.moveTo(spot.x, spot.y, spot.z, boss.getRandom().nextFloat() * 360.0F, 0.0F);
                mob.finalizeSpawn(level, level.getCurrentDifficultyAt(BlockPos.containing(spot)), MobSpawnType.REINFORCEMENT, null);
                if (target != null) {
                    mob.setTarget(target);
                }
                level.addFreshEntity(mob);
            }
        }
        if (ticks >= SubjectZero.LAUGH_TICKS) {
            boss.setAction(SubjectZero.ACTION_NONE);
        }
    }
}
