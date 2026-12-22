package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModSounds;
import com.eygarxion.deadmeridian.world.StatusConfig;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;


public class Swollen extends DeadMeridianZombie {
    public static final int BURST_DELAY = 14;
    private static final float BURST_POWER = 4.0F;

    public Swollen(EntityType<? extends Swollen> type, Level level) {
        super(type, level);
        xpReward = 6;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 6.0)
                .add(Attributes.MOVEMENT_SPEED, 0.17)
                .add(Attributes.ATTACK_DAMAGE, 3.0)
                .add(Attributes.FOLLOW_RANGE, 32.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.4);
    }

    @Override
    protected void tickDeath() {
        deathTime++;
        if (level() instanceof ServerLevel server) {
            if (deathTime % 3 == 0) {
                server.sendParticles(ParticleTypes.SNEEZE, getX(), getY() + 1.0, getZ(), 4, 0.4, 0.4, 0.4, 0.02);
            }
            if (deathTime >= BURST_DELAY) {
                burst(server);
                remove(RemovalReason.KILLED);
            }
        }
    }

    private void burst(ServerLevel server) {
        Explosion explosion = server.explode(this, getX(), getY() + 1.0, getZ(), BURST_POWER, Level.ExplosionInteraction.NONE);
        for (Player player : explosion.getHitPlayers().keySet()) {
            if (!player.isCreative() && !player.isSpectator() && !OutfitArmorItem.fullSet(player, "hazmat")) {
                player.addEffect(new MobEffectInstance(ModEffects.STENCH, StatusConfig.STENCH_SECONDS.get() * 20, 0));
            }
        }
        for (Bandit bandit : server.getEntitiesOfClass(Bandit.class, getBoundingBox().inflate(BURST_POWER * 2.0F))) {
            bandit.addEffect(new MobEffectInstance(ModEffects.STENCH, StatusConfig.STENCH_SECONDS.get() * 20, 0));
        }
        server.sendParticles(ParticleTypes.ITEM_SLIME, getX(), getY() + 1.0, getZ(), 60, 1.2, 0.8, 1.2, 0.15);
        server.sendParticles(ParticleTypes.SNEEZE, getX(), getY() + 1.0, getZ(), 40, 1.6, 1.0, 1.6, 0.05);
    }

    @Override
    public int getAmbientSoundInterval() {
        return 50;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.SWOLLEN_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.SWOLLEN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.SWOLLEN_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 1.2F;
    }
}
