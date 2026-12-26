package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.item.NightVisionGogglesItem;
import com.eygarxion.deadmeridian.network.AccessorySync;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;


public final class AccessoryClient {
    public static int hiddenHead = -1;
    public static boolean hiddenBody;

    private AccessoryClient() {
    }

    public static void apply(AccessorySync payload) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null) {
            return;
        }
        Entity entity = minecraft.level.getEntity(payload.entity());
        if (entity instanceof Player player) {
            AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
            for (int i = 0; i < slots.getSlots() && i < payload.items().size(); i++) {
                slots.setStackInSlot(i, payload.items().get(i));
            }
        }
    }

    public static boolean gogglesDown(Player player) {
        return player != null && NightVisionGogglesItem.isDown(player.getData(ModAttachments.ACCESSORIES).find(ModItems.NIGHT_VISION_GOGGLES.get()));
    }
}
