package com.eygarxion.deadmeridian.world;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;

public final class SeaLife {
    private SeaLife() {
    }

    @SubscribeEvent
    public static void onSpawn(FinalizeSpawnEvent event) {
        MobSpawnType reason = event.getSpawnType();
        if (reason != MobSpawnType.NATURAL && reason != MobSpawnType.CHUNK_GENERATION) {
            return;
        }
        Mob mob = event.getEntity();
        MobCategory category = mob.getType().getCategory();
        boolean big = mob.getBbWidth() > 1.4F;
        float keep;
        int cap;
        double radius;
        switch (category) {
            case WATER_CREATURE -> {
                keep = big ? 0.15F : 0.35F;
                cap = big ? 1 : 3;
                radius = big ? 96.0 : 48.0;
            }
            case WATER_AMBIENT -> {
                keep = 0.35F;
                cap = 6;
                radius = 40.0;
            }
            case UNDERGROUND_WATER_CREATURE, AXOLOTLS -> {
                keep = 0.5F;
                cap = 4;
                radius = 40.0;
            }
            default -> {
                return;
            }
        }
        RandomSource random = mob.getRandom();
        if (random.nextFloat() >= keep) {
            event.setSpawnCancelled(true);
            return;
        }
        if (reason == MobSpawnType.CHUNK_GENERATION) {
            return;
        }
        ServerLevel level = event.getLevel().getLevel();
        int nearby = level.getEntitiesOfClass(Mob.class, new AABB(mob.blockPosition()).inflate(radius, 24.0, radius),
                other -> other != mob && other.isAlive() && (big ? other.getType() == mob.getType() : other.getType().getCategory() == category))
                        .size();
        if (nearby >= cap) {
            event.setSpawnCancelled(true);
        }
    }
}
