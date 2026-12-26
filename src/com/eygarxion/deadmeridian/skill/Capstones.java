package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.world.Stealth;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

public final class Capstones {
    private static final String LAST_STAND = "DeadMeridianLastStand";
    private static final int LAST_STAND_COOLDOWN = 12000;
    private static final double GHOST_RANGE = 5.0;

    private Capstones() {
    }

    public static float fuel(Entity driver) {
        return driver instanceof Player player ? (float) SkillEffects.value(player, ModAttributes.FUEL_ECONOMY) : 1.0F;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            lastStand(player, event);
            return;
        }
        if (event.getSource().getEntity() instanceof ServerPlayer killer && event.getSource().getDirectEntity() == killer
                && SkillEffects.value(killer, ModAttributes.BLOODLUST) > 0.0) {
            killer.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 120, 0, false, false, true));
            killer.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 120, 0, false, false, true));
            killer.heal(2.0F);
        }
    }

    private static void lastStand(ServerPlayer player, LivingDeathEvent event) {
        if (SkillEffects.value(player, ModAttributes.LAST_STAND) <= 0.0 || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            return;
        }
        long now = player.serverLevel().getGameTime();
        CompoundTag data = player.getPersistentData();
        if (data.contains(LAST_STAND) && now - data.getLong(LAST_STAND) < LAST_STAND_COOLDOWN) {
            return;
        }
        data.putLong(LAST_STAND, now);
        event.setCanceled(true);
        player.setHealth(4.0F);
        player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 2));
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 1));
        player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 1.5F, 0.8F);
        player.displayClientMessage(Component.translatable("message.deadmeridian.last_stand"), true);
    }

    @SubscribeEvent
    public static void onClone(PlayerEvent.Clone event) {
        CompoundTag old = event.getOriginal().getPersistentData();
        if (old.contains(LAST_STAND)) {
            event.getEntity().getPersistentData().putLong(LAST_STAND, old.getLong(LAST_STAND));
        }
    }

    @SubscribeEvent
    public static void onChangeTarget(LivingChangeTargetEvent event) {
        if (!(event.getNewAboutToBeSetTarget() instanceof Player player) || !Stealth.low(player)
                || !event.getEntity().getType().is(ModTags.ZOMBIES)) {
            return;
        }
        if (SkillEffects.value(player, ModAttributes.GHOST) > 0.0 && event.getEntity().distanceToSqr(player) > GHOST_RANGE * GHOST_RANGE) {
            event.setCanceled(true);
        }
    }
}
