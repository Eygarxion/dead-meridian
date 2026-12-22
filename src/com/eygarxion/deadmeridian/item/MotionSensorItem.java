package com.eygarxion.deadmeridian.item;

import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import java.util.List;


public class MotionSensorItem extends AccessoryItem {
    private static final String MUTED = "Muted";

    public MotionSensorItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        if (!player.isSecondaryUseActive()) {
            return super.use(level, player, hand);
        }
        ItemStack held = player.getItemInHand(hand);
        if (!level.isClientSide) {
            boolean muted = !muted(held);
            CustomData.update(DataComponents.CUSTOM_DATA, held, tag -> tag.putBoolean(MUTED, muted));
            level.playSound(null, player.blockPosition(), SoundEvents.LEVER_CLICK, SoundSource.PLAYERS, 0.4F, 1.6F);
            player.displayClientMessage(state(muted), true);
        }
        return InteractionResultHolder.sidedSuccess(held, level.isClientSide);
    }

    public static boolean muted(ItemStack stack) {
        return stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag().getBoolean(MUTED);
    }

    private static Component state(boolean muted) {
        return Component.translatable(muted ? "message.deadmeridian.sensor.muted" : "message.deadmeridian.sensor.unmuted");
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("item.deadmeridian.motion_sensor.use").withStyle(ChatFormatting.DARK_GRAY));
        tooltip.add(state(muted(stack)).copy().withStyle(ChatFormatting.DARK_GREEN));
    }
}
