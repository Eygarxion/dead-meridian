package com.eygarxion.deadmeridian.compat;

import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import net.p3pp3rf1y.sophisticatedbackpacks.util.PlayerInventoryProvider;

import java.util.Set;

public final class BackpackCompat {
    private static final Set<String> SLOT = Set.of("accessory");

    private BackpackCompat() {
    }

    public static void register() {
        PlayerInventoryProvider.get().addPlayerInventoryHandler("deadmeridian", player -> SLOT, (player, identifier) -> 1,
                (player, identifier, slot) -> player.getData(ModAttachments.ACCESSORIES).getStackInSlot(AccessorySlots.BACK), false, true, false,
                true);
    }
}
