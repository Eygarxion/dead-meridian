package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.WrappedGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

public final class Disguise {
    public static final String CAMOUFLAGE = "camouflage";
    public static final String GORE = "gore";
    private static final double AT_HAND = 12.0;
    private static final double SEEN = 40.0;
    private static final double FORGET = 48.0;
    private static final int CAUGHT_TICKS = 200;
    private static final Set<UUID> DRESSED = new HashSet<>();

    private Disguise() {
    }

    public static double sight(Player player) {
        return OutfitArmorItem.fullSet(player, CAMOUFLAGE) ? NoiseConfig.CAMOUFLAGE_SIGHT.get() : 1.0;
    }

    public static boolean wearing(Player player) {
        return OutfitArmorItem.fullSet(player, GORE);
    }

    public static boolean hidden(Player player) {
        return !player.hasEffect(ModEffects.EXPOSED) && wearing(player);
    }

    public static boolean gullible(Mob mob) {
        return mob.getType().is(ModTags.ZOMBIES) && !mob.getType().is(ModTags.BOSSES) && !mob.getTags().contains(RaidManager.TAG);
    }

    public static boolean fools(Mob mob, Player player) {
        return gullible(mob) && hidden(player);
    }

    public static boolean covers(Player player, NoiseKind kind) {
        return !kind.loud() && hidden(player);
    }

    public static void heard(ServerPlayer player, Vec3 pos, NoiseKind kind) {
        if (kind.loud() && player.distanceToSqr(pos) < AT_HAND * AT_HAND && wearing(player)) {
            expose(player, NoiseConfig.EXPOSED_SECONDS.get() * 20,
                    Component.translatable("message.deadmeridian.disguise_noise", kind.label(), kind.level()));
        }
    }

    private static void expose(ServerPlayer player, int ticks, Component reason) {
        if (player.isCreative() || player.isSpectator()) {
            return;
        }
        MobEffectInstance active = player.getEffect(ModEffects.EXPOSED);
        if (active == null) {
            player.displayClientMessage(reason.copy().withStyle(ChatFormatting.RED), true);
        } else if (active.getDuration() >= ticks) {
            return;
        }
        player.addEffect(new MobEffectInstance(ModEffects.EXPOSED, ticks, 0, false, false, true));
    }

    private static boolean chased(ServerPlayer player) {
        return !player.serverLevel().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(SEEN),
                mob -> mob.getTarget() == player && gullible(mob)).isEmpty();
    }

    private static void lose(ServerPlayer player) {
        for (Mob mob : player.serverLevel().getEntitiesOfClass(Mob.class, player.getBoundingBox().inflate(FORGET),
                mob -> mob.getTarget() == player && gullible(mob))) {
            mob.targetSelector.getAvailableGoals().stream().filter(WrappedGoal::isRunning).forEach(WrappedGoal::stop);
            mob.setTarget(null);
            mob.getNavigation().stop();
        }
    }

    @SubscribeEvent
    public static void onTarget(LivingChangeTargetEvent event) {
        if (event.getNewAboutToBeSetTarget() instanceof Player player && event.getEntity() instanceof Mob mob && fools(mob, player)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onHurt(LivingIncomingDamageEvent event) {
        if (event.getSource().getEntity() instanceof ServerPlayer player && event.getEntity().getType().is(ModTags.ZOMBIES) && wearing(player)) {
            expose(player, NoiseConfig.EXPOSED_SECONDS.get() * 20, Component.translatable("message.deadmeridian.disguise_attack"));
        } else if (event.getEntity() instanceof ServerPlayer player && player.hasEffect(ModEffects.EXPOSED)
                && event.getSource().getEntity() instanceof Mob mob && gullible(mob)) {
            expose(player, CAUGHT_TICKS, Component.empty());
        }
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % 20 != 0) {
            return;
        }
        if (!wearing(player)) {
            DRESSED.remove(player.getUUID());
        } else if (DRESSED.add(player.getUUID()) && !player.hasEffect(ModEffects.EXPOSED)) {
            if (chased(player)) {
                expose(player, CAUGHT_TICKS, Component.translatable("message.deadmeridian.disguise_seen"));
            } else {
                player.displayClientMessage(Component.translatable("message.deadmeridian.disguise_on").withStyle(ChatFormatting.GREEN), true);
            }
        } else if (hidden(player)) {
            lose(player);
        }
    }

    @SubscribeEvent
    public static void onExpired(MobEffectEvent.Expired event) {
        if (event.getEntity() instanceof ServerPlayer player && event.getEffectInstance() != null
                && event.getEffectInstance().is(ModEffects.EXPOSED) && wearing(player)) {
            lose(player);
            player.displayClientMessage(Component.translatable("message.deadmeridian.disguise_back").withStyle(ChatFormatting.GREEN), true);
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        DRESSED.remove(event.getEntity().getUUID());
    }
}
