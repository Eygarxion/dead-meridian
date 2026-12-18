package com.helcar.kiyamet.client;

import com.helcar.kiyamet.accessory.AccessorySlots;
import com.helcar.kiyamet.item.NightVisionGogglesItem;
import com.helcar.kiyamet.network.AccessorySync;
import com.helcar.kiyamet.registry.ModAttachments;
import com.helcar.kiyamet.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;


public final class AccessoryClient {
    public static int hiddenHead = -1;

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
