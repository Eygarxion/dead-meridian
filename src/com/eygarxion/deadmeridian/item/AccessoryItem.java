package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import java.util.List;


public class AccessoryItem extends Item {
    public AccessoryItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack held = player.getItemInHand(hand);
        AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
        for (int i = 0; i < slots.getSlots(); i++) {
            if (slots.getStackInSlot(i).isEmpty() && slots.isItemValid(i, held)) {
                if (!level.isClientSide) {
                    slots.setStackInSlot(i, held.copyWithCount(1));
                    held.shrink(1);
                    level.playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_LEATHER.value(), SoundSource.PLAYERS, 0.6F, 1.2F);
                }
                return InteractionResultHolder.sidedSuccess(held, level.isClientSide);
            }
        }
        return InteractionResultHolder.pass(held);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
    }
}
