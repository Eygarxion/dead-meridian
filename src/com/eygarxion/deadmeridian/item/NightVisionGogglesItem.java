package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;


public class NightVisionGogglesItem extends Item {
    private static final String DOWN = "Down";

    public NightVisionGogglesItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack held = player.getItemInHand(hand);
        AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
        for (int i = 0; i < slots.getSlots(); i++) {
            if (slots.getStackInSlot(i).isEmpty() && slots.isItemValid(i, held)) {
                if (!level.isClientSide) {
                    ItemStack worn = held.copyWithCount(1);
                    if (!isDown(worn)) {
                        toggle(worn);
                    }
                    slots.setStackInSlot(i, worn);
                    held.shrink(1);
                    level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.PLAYERS, 0.6F, 1.4F);
                    player.displayClientMessage(Component.translatable("message.deadmeridian.goggles.down"), true);
                }
                return InteractionResultHolder.sidedSuccess(held, level.isClientSide);
            }
        }
        return InteractionResultHolder.pass(held);
    }

    public static boolean isDown(ItemStack stack) {
        return stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag().getBoolean(DOWN);
    }

    public static void toggle(ItemStack stack) {
        boolean down = !isDown(stack);
        CustomData.update(DataComponents.CUSTOM_DATA, stack, tag -> tag.putBoolean(DOWN, down));
    }
}
