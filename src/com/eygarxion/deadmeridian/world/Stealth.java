package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.parkour.Lean;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingEvent;

public final class Stealth {
    public static final String DOZING = "deadmeridian_dozing";
    private static final ResourceLocation DOZE_SIGHT = DeadMeridian.id("dozing");
    private static final double DOZE_RANGE = -0.65;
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

    public static boolean dozing(Mob mob) {
        return mob.getTags().contains(DOZING);
    }

    public static void doze(Mob mob) {
        mob.addTag(DOZING);
        AttributeInstance range = mob.getAttribute(Attributes.FOLLOW_RANGE);
        if (range != null && !range.hasModifier(DOZE_SIGHT)) {
            range.addPermanentModifier(new AttributeModifier(DOZE_SIGHT, DOZE_RANGE, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }

    public static void wake(Mob mob) {
        mob.removeTag(DOZING);
        AttributeInstance range = mob.getAttribute(Attributes.FOLLOW_RANGE);
        if (range != null) {
            range.removeModifier(DOZE_SIGHT);
        }
    }

    @SubscribeEvent
    public static void onVisibility(LivingEvent.LivingVisibilityEvent event) {
        if (event.getEntity() instanceof Player player && prone(player) && !player.isShiftKeyDown()) {
            event.modifyVisibility(PRONE_VISIBILITY);
        }
        if (event.getEntity() instanceof Player player && Lean.side(player) != 0) {
            event.modifyVisibility(LEAN_VISIBILITY);
        }
    }
}
