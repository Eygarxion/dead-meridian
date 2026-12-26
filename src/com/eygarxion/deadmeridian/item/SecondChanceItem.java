package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.compat.SkillReset;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.neoforged.fml.ModList;

import java.util.List;

public class SecondChanceItem extends Item {
    public SecondChanceItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer server)) {
            return InteractionResultHolder.success(stack);
        }
        if (!ModList.get().isLoaded(SkillReset.MOD)) {
            server.displayClientMessage(Component.translatable("message.deadmeridian.second_chance.missing"), true);
            return InteractionResultHolder.fail(stack);
        }
        if (!SkillReset.reset(server)) {
            server.displayClientMessage(Component.translatable("message.deadmeridian.second_chance.nothing"), true);
            return InteractionResultHolder.fail(stack);
        }
        stack.consume(1, player);
        player.getCooldowns().addCooldown(this, 40);
        level.playSound(null, player.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 0.5F, 1.2F);
        server.displayClientMessage(Component.translatable("message.deadmeridian.second_chance.done"), true);
        return InteractionResultHolder.consume(stack);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.deadmeridian.second_chance.desc").withStyle(ChatFormatting.GRAY));
    }
}
