package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;


public class BiteGuardItem extends AccessoryItem {
    public BiteGuardItem(Properties properties) {
        super(properties);
    }

    @Override
    public boolean isValidRepairItem(ItemStack stack, ItemStack material) {
        return material.is(Items.LEATHER);
    }

    @Override
    public boolean isEnchantable(ItemStack stack) {
        return false;
    }

    public static boolean absorb(ServerPlayer player) {
        AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
        ItemStack guard = slots.getStackInSlot(AccessorySlots.ARM);
        if (!guard.is(ModItems.BITE_GUARD.get())) {
            return false;
        }
        guard.hurtAndBreak(1, player.serverLevel(), player, item -> {
            slots.setStackInSlot(AccessorySlots.ARM, ItemStack.EMPTY);
            player.serverLevel().playSound(null, player.blockPosition(), SoundEvents.ITEM_BREAK, SoundSource.PLAYERS, 0.8F, 0.9F);
        });
        return true;
    }
}
