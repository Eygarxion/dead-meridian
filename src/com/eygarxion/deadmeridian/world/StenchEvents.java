package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;


public final class StenchEvents {
    private static final double LURE_RANGE = 56.0;
    private static final int CROWD_LIMIT = 14;

    private StenchEvents() {
    }

    @SubscribeEvent
    public static void onPlayerTick(PlayerTickEvent.Post event) {
        Player player = event.getEntity();
        if (!player.isCreative() && !player.isSpectator()) {
            lure(player);
        }
    }

    public static void lure(LivingEntity carrier) {
        if (!(carrier.level() instanceof ServerLevel level) || !carrier.hasEffect(ModEffects.STENCH)) {
            return;
        }
        if (carrier.isInWater()) {
            carrier.removeEffect(ModEffects.STENCH);
            return;
        }
        if (carrier.tickCount % 20 == 0) {
            for (Mob mob : level.getEntitiesOfClass(Mob.class, carrier.getBoundingBox().inflate(LURE_RANGE),
                    m -> m.isAlive() && m.getTarget() == null && m.getType().is(ModTags.ZOMBIES))) {
                mob.setTarget(carrier);
            }
        }
        if (carrier.tickCount % 200 == 0 && level.getRandom().nextFloat() < 0.55F) {
            int nearby = level.getEntitiesOfClass(Mob.class, carrier.getBoundingBox().inflate(32.0), m -> m.getType().is(ModTags.ZOMBIES)).size();
            if (nearby < CROWD_LIMIT) {
                Hordes.summon(level, carrier, 1 + level.getRandom().nextInt(2), 16, 28);
            }
        }
    }
}
