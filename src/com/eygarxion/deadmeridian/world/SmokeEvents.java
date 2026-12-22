package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.registry.ModEffects;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingChangeTargetEvent;


public final class SmokeEvents {
    private SmokeEvents() {
    }

    @SubscribeEvent
    public static void onChangeTarget(LivingChangeTargetEvent event) {
        LivingEntity target = event.getNewAboutToBeSetTarget();
        if (target == null) {
            return;
        }
        if (event.getEntity().hasEffect(ModEffects.SMOKE_BLIND)
                || event.getEntity().getType().is(ModTags.ZOMBIES) && target.getType().is(ModTags.ZOMBIES)) {
            event.setCanceled(true);
        }
    }
}
