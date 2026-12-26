package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;

public class Runner extends DeadMeridianZombie {
    private static final AttributeModifier SPRINT = new AttributeModifier(DeadMeridian.id("runner_sprint"), 0.16,
            AttributeModifier.Operation.ADD_VALUE);

    public Runner(EntityType<? extends Runner> type, Level level) {
        super(type, level);
        xpReward = 7;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 18.0)
                .add(Attributes.MOVEMENT_SPEED, 0.23)
                .add(Attributes.ATTACK_DAMAGE, 3.0)
                .add(Attributes.FOLLOW_RANGE, 40.0)
                .add(Attributes.STEP_HEIGHT, 1.0);
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        AttributeInstance speed = getAttribute(Attributes.MOVEMENT_SPEED);
        boolean chasing = getTarget() != null && getTarget().isAlive();
        if (chasing && !speed.hasModifier(SPRINT.id())) {
            speed.addTransientModifier(SPRINT);
        } else if (!chasing && speed.hasModifier(SPRINT.id())) {
            speed.removeModifier(SPRINT.id());
        }
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.RUNNER_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.RUNNER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.RUNNER_DEATH.get();
    }
}
