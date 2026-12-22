package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import team.creative.playerrevive.api.IBleeding;
import team.creative.playerrevive.server.PlayerReviveServer;


public final class ReviveCompat {
    private static final double CALM_RADIUS = 48.0;
    private static final int SWEEP = 5;

    private ReviveCompat() {
    }

    public static void register() {
        Downed.enable();
        NeoForge.EVENT_BUS.addListener(ReviveCompat::onTarget);
        NeoForge.EVENT_BUS.addListener(ReviveCompat::onTick);
        NeoForge.EVENT_BUS.addListener(EventPriority.HIGH, ReviveCompat::onIncoming);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, ReviveCompat::onAttack);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, ReviveCompat::onUseItem);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, ReviveCompat::onUseBlock);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOW, ReviveCompat::onUseEntity);
    }

    static boolean bleeding(Player player) {
        return PlayerReviveServer.isBleeding(player);
    }

    private static void onTarget(LivingChangeTargetEvent event) {
        if (Downed.is(event.getNewAboutToBeSetTarget())) {
            event.setNewAboutToBeSetTarget(null);
        }
    }

    private static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % SWEEP != 0 || !bleeding(player)) {
            return;
        }
        IBleeding state = PlayerReviveServer.getBleeding(player);
        DamageSource cause = state.getSource(player.registryAccess());
        if (cause != null && (cause.is(ModTags.INFECTION) || cause.is(ModTags.RADIATION))) {
            PlayerReviveServer.kill(player);
            return;
        }
        for (Mob mob : player.level().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(CALM_RADIUS), m -> m.getTarget() == player)) {
            mob.setTarget(null);
            mob.getNavigation().stop();
        }
    }

    private static void onIncoming(LivingIncomingDamageEvent event) {
        if (event.getSource().is(ModTags.BLEEDING) && Downed.is(event.getEntity())) {
            event.setCanceled(true);
        }
    }

    private static void onAttack(AttackEntityEvent event) {
        if (Downed.is(event.getEntity())) {
            event.setCanceled(true);
        }
    }

    private static void onUseItem(PlayerInteractEvent.RightClickItem event) {
        if (Downed.is(event.getEntity())) {
            event.setCancellationResult(InteractionResult.FAIL);
            event.setCanceled(true);
        }
    }

    private static void onUseBlock(PlayerInteractEvent.RightClickBlock event) {
        if (Downed.is(event.getEntity())) {
            event.setCancellationResult(InteractionResult.FAIL);
            event.setCanceled(true);
        }
    }

    private static void onUseEntity(PlayerInteractEvent.EntityInteract event) {
        if (Downed.is(event.getEntity())) {
            event.setCancellationResult(InteractionResult.FAIL);
            event.setCanceled(true);
        }
    }
}
