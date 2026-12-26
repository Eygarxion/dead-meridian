package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import org.joml.Vector3f;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public final class BloodTrail {
    private static final float WOUNDED = 0.5F;
    private static final int DROP_EVERY = 15;
    private static final double SPACING_SQ = 2.25;
    private static final DustParticleOptions BLOOD = new DustParticleOptions(new Vector3f(0.42F, 0.02F, 0.02F), 1.2F);

    public record Drop(Vec3 pos, long time) {
    }

    public record Lead(ServerPlayer player, Drop drop) {
    }

    private static final Map<UUID, Deque<Drop>> TRAILS = new HashMap<>();

    private BloodTrail() {
    }

    @SubscribeEvent
    public static void onHurt(LivingDamageEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.isCreative() || player.isSpectator() || !player.isAlive()
                || event.getNewDamage() <= 0.0F || player.hasEffect(ModEffects.BLEEDING) || !event.getSource().is(ModTags.CAUSES_BLEEDING)) {
            return;
        }
        double threshold = player.getMaxHealth() * WOUNDED * SkillEffects.value(player, ModAttributes.BLEED_THRESHOLD);
        if (player.getHealth() > threshold) {
            return;
        }
        int min = ConfigCheck.bleedMin();
        int seconds = min + player.getRandom().nextInt(Math.max(1, ConfigCheck.bleedMax() - min + 1));
        player.addEffect(new MobEffectInstance(ModEffects.BLEEDING, seconds * 20, 0, false, true, true));
        PlayerVoices.say(player, "bleeding");
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.isCreative() || player.isSpectator() || !player.isAlive()) {
            return;
        }
        if (player.tickCount % 200 == 0 && TRAILS.containsKey(player.getUUID()) && trail(player, player.serverLevel().getGameTime()) == null) {
            TRAILS.remove(player.getUUID());
        }
        MobEffectInstance bleeding = player.getEffect(ModEffects.BLEEDING);
        if (bleeding == null) {
            return;
        }
        int interval = StatusConfig.BLEED_INTERVAL.get() * 20;
        float damage = StatusConfig.BLEED_DAMAGE.get().floatValue();
        if (bleeding.getDuration() % interval == 0 && damage > 0.0F && player.getHealth() > damage + 2.0F) {
            player.hurt(ModTags.damage(player.level(), ModTags.BLEEDING), damage);
        }
        if (player.tickCount % DROP_EVERY != 0) {
            return;
        }
        ServerLevel level = player.serverLevel();
        Vec3 pos = player.position();
        level.sendParticles(BLOOD, pos.x, pos.y + 0.1, pos.z, 3, 0.2, 0.02, 0.2, 0.0);
        Deque<Drop> trail = TRAILS.computeIfAbsent(player.getUUID(), key -> new ArrayDeque<>());
        Drop last = trail.peekLast();
        if (last == null || last.pos().distanceToSqr(pos) > SPACING_SQ) {
            trail.addLast(new Drop(pos, level.getGameTime()));
            if (trail.size() > NoiseConfig.BLOOD_DROPS.get()) {
                trail.removeFirst();
            }
        }
    }

    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        TRAILS.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        TRAILS.remove(event.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        TRAILS.clear();
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        TRAILS.remove(event.getEntity().getUUID());
    }

    public static Lead sniff(Mob mob, double range) {
        if (!(mob.level() instanceof ServerLevel level)) {
            return null;
        }
        long now = level.getGameTime();
        double rangeSq = range * range;
        Lead best = null;
        for (ServerPlayer player : level.players()) {
            Deque<Drop> trail = trail(player, now);
            if (trail == null) {
                continue;
            }
            for (Drop drop : trail) {
                if (mob.distanceToSqr(drop.pos()) <= rangeSq && (best == null || drop.time() > best.drop().time())) {
                    best = new Lead(player, drop);
                }
            }
        }
        return best;
    }

    public static Drop ahead(Player player, Mob mob, long after, double reach) {
        Deque<Drop> trail = trail(player, mob.level().getGameTime());
        if (trail == null) {
            return null;
        }
        double reachSq = reach * reach;
        Drop best = null;
        for (Drop drop : trail) {
            if (drop.time() > after && mob.distanceToSqr(drop.pos()) <= reachSq) {
                best = drop;
            }
        }
        return best;
    }

    private static Deque<Drop> trail(Player player, long now) {
        if (!player.isAlive() || player.isCreative() || player.isSpectator()) {
            return null;
        }
        Deque<Drop> trail = TRAILS.get(player.getUUID());
        if (trail == null) {
            return null;
        }
        while (!trail.isEmpty() && now - trail.peekFirst().time() > NoiseConfig.BLOOD_LIFETIME.get()) {
            trail.removeFirst();
        }
        return trail.isEmpty() ? null : trail;
    }
}
