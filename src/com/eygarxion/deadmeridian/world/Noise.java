package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.Map;
import java.util.WeakHashMap;

public final class Noise {
    private static final Map<Mob, Vec3> HEARD = new WeakHashMap<>();

    private Noise() {
    }

    public interface Listener {
        double hearingMultiplier();

        void hear(Vec3 pos, LivingEntity source, double loudness);
    }

    public static void emit(ServerLevel level, Vec3 pos, double radius, LivingEntity source, NoiseKind kind) {
        if (radius <= 0.0) {
            return;
        }
        if (source instanceof ServerPlayer player) {
            if (Disguise.covers(player, kind)) {
                return;
            }
            Disguise.heard(player, pos, kind);
            radius *= Threat.noise(player);
        }
        radius *= weather(level, pos);
        AABB area = new AABB(pos, pos).inflate(radius * 1.6);
        for (Mob mob : level.getEntitiesOfClass(Mob.class, area, m -> m.isAlive() && m.getType().is(ModTags.ZOMBIES))) {
            double reach = radius * (mob instanceof Listener listener ? listener.hearingMultiplier() : 1.0);
            double distSq = mob.distanceToSqr(pos);
            if (distSq > reach * reach) {
                continue;
            }
            if (mob instanceof Listener listener) {
                listener.hear(pos, source, radius);
                continue;
            }
            if (mob.getTarget() != null) {
                continue;
            }
            if (source instanceof Player player && distSq < reach * reach * 0.16 && !player.isCreative() && !player.isSpectator()
                    && !Disguise.fools(mob, player)) {
                mob.setTarget(player);
            } else {
                HEARD.put(mob, pos);
            }
        }
    }

    public static double weather(ServerLevel level, Vec3 pos) {
        float rain = level.getRainLevel(1.0F);
        if (rain <= 0.0F) {
            return 1.0;
        }
        BlockPos at = BlockPos.containing(pos);
        if (level.getBiome(at).value().getPrecipitationAt(at) == Biome.Precipitation.NONE) {
            return 1.0;
        }
        double wet = 1.0 + (ProgressionConfig.RAIN_NOISE.get() - 1.0) * rain;
        return wet + (ProgressionConfig.STORM_NOISE.get() - ProgressionConfig.RAIN_NOISE.get()) * level.getThunderLevel(1.0F);
    }

    public static void lure(Mob mob, Vec3 pos) {
        HEARD.putIfAbsent(mob, pos);
    }

    public static Vec3 peek(Mob mob) {
        return HEARD.get(mob);
    }

    public static void forget(Mob mob) {
        HEARD.remove(mob);
    }
}
