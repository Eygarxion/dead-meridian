package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import net.minecraft.tags.DamageTypeTags;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;


public final class OutfitPerks {
    private OutfitPerks() {
    }

    @SubscribeEvent
    public static void onIncomingDamage(LivingIncomingDamageEvent event) {
        if (event.getSource().is(DamageTypeTags.IS_FIRE)) {
            int pieces = OutfitArmorItem.piecesWorn(event.getEntity(), "firefighter");
            if (pieces > 0) {
                event.setAmount(event.getAmount() * (1.0F - 0.2F * pieces));
            }
        }
    }
}
