package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.parkour.Lean;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingEvent;

public final class Stealth {
    private static final double PRONE_VISIBILITY = 0.8;
    private static final double LEAN_VISIBILITY = 0.6;

    private Stealth() {
    }

    public static boolean prone(Player player) {
        return player.getPose() == Pose.SWIMMING && !player.isInWater();
    }

    public static boolean low(Player player) {
        return player.isShiftKeyDown() || prone(player);
    }

    @SubscribeEvent
    public static void onVisibility(LivingEvent.LivingVisibilityEvent event) {
        if (event.getEntity() instanceof Player player && prone(player) && !player.isShiftKeyDown()) {
            event.modifyVisibility(PRONE_VISIBILITY);
        }
        if (event.getEntity() instanceof Player player && event.getLookingEntity() != null && event.getLookingEntity().getType().is(ModTags.ZOMBIES)) {
            event.modifyVisibility(Disguise.sight(player));
        }
        if (event.getEntity() instanceof Player player && Lean.side(player) != 0) {
            event.modifyVisibility(LEAN_VISIBILITY);
        }
    }
}
