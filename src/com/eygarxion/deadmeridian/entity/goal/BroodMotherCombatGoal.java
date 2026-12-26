package com.eygarxion.deadmeridian.entity.goal;

import com.eygarxion.deadmeridian.entity.BroodMother;
import com.eygarxion.deadmeridian.entity.Crawler;
import com.eygarxion.deadmeridian.entity.projectile.AcidSpit;
import com.eygarxion.deadmeridian.registry.ModEntities;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

public class BroodMotherCombatGoal extends Goal {
    private static final double SPEED = 0.9;
    private static final int CRAWLER_CAP = 8;

    private final BroodMother boss;
    private LivingEntity target;
    private int birthCooldown = 160;
    private int spitCooldown = 60;
    private int slamCooldown;
    private int ticks;
    private int pendingBirth;

    public BroodMotherCombatGoal(BroodMother boss) {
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
        return canUse() || boss.getAction() != BroodMother.ACTION_NONE;
    }

    @Override
    public void start() {
        boss.setAggressive(true);
    }

    @Override
    public void stop() {
        boss.setAction(BroodMother.ACTION_NONE);
        boss.setAggressive(false);
        boss.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        birthCooldown = Math.max(0, birthCooldown - 1);
        spitCooldown = Math.max(0, spitCooldown - 1);
        slamCooldown = Math.max(0, slamCooldown - 1);
        if (boss.nextBurst()) {
            pendingBirth += 3;
        }
        switch (boss.getAction()) {
            case BroodMother.ACTION_BIRTH -> birth();
            case BroodMother.ACTION_SPIT -> spit();
            case BroodMother.ACTION_SLAM -> slam();
            default -> decide();
        }
    }

    private int crawlers() {
        return boss.level().getEntitiesOfClass(Crawler.class, boss.getBoundingBox().inflate(32.0), Crawler::isAlive).size();
    }

    private void decide() {
        if (target == null) {
            return;
        }
        boss.getLookControl().setLookAt(target, 20.0F, 20.0F);
        double distance = boss.distanceTo(target);
        if ((pendingBirth > 0 || birthCooldown == 0) && crawlers() < CRAWLER_CAP) {
            begin(BroodMother.ACTION_BIRTH);
            boss.playSound(ModSounds.BROOD_MOTHER_BIRTH.get(), 2.0F, 1.0F);
            return;
        }
        if (distance < 5.0 && slamCooldown == 0) {
            begin(BroodMother.ACTION_SLAM);
            return;
        }
        if (distance > 5.0 && distance < 22.0 && spitCooldown == 0 && boss.getSensing().hasLineOfSight(target)) {
            begin(BroodMother.ACTION_SPIT);
            return;
        }
        if (boss.getNavigation().isDone() || boss.tickCount % 15 == 0) {
            boss.getNavigation().moveTo(target, boss.enraged() ? 1.2 : 1.0);
        }
    }

    private void begin(byte action) {
        ticks = 0;
        boss.getNavigation().stop();
        boss.setAction(action);
    }

    private void birth() {
        ticks++;
        if (ticks == 18 && boss.level() instanceof ServerLevel level) {
            int count = Math.max(pendingBirth, 2 + boss.getRandom().nextInt(2));
            count = Math.min(count, CRAWLER_CAP - crawlers() + 1);
            for (int i = 0; i < count; i++) {
                Crawler crawler = ModEntities.CRAWLER.get().create(level);
                if (crawler == null) {
                    continue;
                }
                double angle = boss.getRandom().nextDouble() * Math.PI * 2.0;
                Vec3 at = boss.position().add(Math.cos(angle) * 1.8, 0.6, Math.sin(angle) * 1.8);
                crawler.moveTo(at.x, at.y, at.z, boss.getRandom().nextFloat() * 360.0F, 0.0F);
                crawler.finalizeSpawn(level, level.getCurrentDifficultyAt(boss.blockPosition()), MobSpawnType.REINFORCEMENT, null);
                crawler.setDeltaMovement(Math.cos(angle) * 0.35, 0.35, Math.sin(angle) * 0.35);
                crawler.setTarget(target);
                level.addFreshEntity(crawler);
            }
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.RED_MUSHROOM_BLOCK.defaultBlockState()),
                    boss.getX(), boss.getY() + 1.6, boss.getZ(), 40, 0.8, 0.4, 0.8, 0.15);
            pendingBirth = 0;
        }
        if (ticks >= BroodMother.BIRTH_TICKS) {
            boss.setAction(BroodMother.ACTION_NONE);
            birthCooldown = boss.enraged() ? 180 : 260;
        }
    }

    private void spit() {
        ticks++;
        if (target != null) {
            boss.getLookControl().setLookAt(target, 40.0F, 40.0F);
        }
        if (ticks == 10 && target != null) {
            for (int i = 0; i < (boss.enraged() ? 3 : 1); i++) {
                AcidSpit glob = new AcidSpit(boss.level(), boss);
                Vec3 mouth = boss.getEyePosition().add(boss.getLookAngle().scale(1.2));
                glob.setPos(mouth.x, mouth.y, mouth.z);
                Vec3 aim = target.position().add((boss.getRandom().nextDouble() - 0.5) * i * 3.0, 0.5,
                        (boss.getRandom().nextDouble() - 0.5) * i * 3.0);
                double dx = aim.x - mouth.x;
                double dz = aim.z - mouth.z;
                double flat = Math.sqrt(dx * dx + dz * dz);
                double time = flat / SPEED;
                double dy = aim.y - mouth.y + 0.5 * 0.045 * time * time;
                glob.shoot(dx, dy, dz, (float) Math.sqrt(flat * flat + dy * dy) / (float) time, 1.0F);
                boss.level().addFreshEntity(glob);
            }
            boss.playSound(ModSounds.BROOD_MOTHER_SPIT.get(), 1.8F, 0.9F);
        }
        if (ticks >= BroodMother.SPIT_TICKS) {
            boss.setAction(BroodMother.ACTION_NONE);
            spitCooldown = boss.enraged() ? 50 : 80;
        }
    }

    private void slam() {
        ticks++;
        if (ticks == 8 && target != null && boss.distanceTo(target) < 6.0) {
            boss.doHurtTarget(target);
            Vec3 push = target.position().subtract(boss.position()).normalize();
            target.push(push.x * 1.2, 0.45, push.z * 1.2);
            boss.playSound(ModSounds.BROOD_MOTHER_STEP.get(), 2.0F, 0.6F);
        }
        if (ticks >= BroodMother.SLAM_TICKS) {
            boss.setAction(BroodMother.ACTION_NONE);
            slamCooldown = 22;
        }
    }
}
