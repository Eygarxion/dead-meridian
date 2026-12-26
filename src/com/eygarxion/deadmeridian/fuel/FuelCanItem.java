package com.eygarxion.deadmeridian.fuel;

import com.eygarxion.deadmeridian.block.VehicleBlock;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import java.util.List;

public class FuelCanItem extends Item {
    private final boolean filled;

    public FuelCanItem(Item.Properties properties, boolean filled) {
        super(properties);
        this.filled = filled;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        BlockState state = level.getBlockState(pos);
        Player player = context.getPlayer();
        boolean pump = state.is(ModTags.FUEL_PUMPS);
        if (player == null || !pump && !(state.getBlock() instanceof VehicleBlock)) {
            return InteractionResult.PASS;
        }
        if (!(level instanceof ServerLevel server)) {
            return InteractionResult.SUCCESS;
        }
        int held = Fuel.amount(context.getItemInHand());
        if (held >= Fuel.FULL) {
            player.displayClientMessage(Component.translatable("message.deadmeridian.fuel.can_full"), true);
            return InteractionResult.CONSUME;
        }
        BlockPos base = FuelReserves.base(pos, state);
        int stored = pump ? FuelReserves.left(server, base) : ((VehicleBlock) state.getBlock()).fuel(level, pos, state);
        if (stored <= 0) {
            player.displayClientMessage(Component.translatable(pump ? "message.deadmeridian.fuel.pump_empty"
                    : "message.deadmeridian.fuel.wreck_empty"), true);
            return InteractionResult.CONSUME;
        }
        int moved = Math.min(stored, Fuel.FULL - held);
        if (pump) {
            FuelReserves.set(server, base, stored - moved);
        } else {
            ((VehicleBlock) state.getBlock()).drain(level, pos, state, moved);
        }
        Fuel.replace(player, context.getHand(), Fuel.can(held + moved));
        level.playSound(null, pos, SoundEvents.BUCKET_FILL, SoundSource.BLOCKS, 1.0F, 0.8F);
        player.displayClientMessage(Component.translatable("message.deadmeridian.fuel.siphoned", held + moved, stored - moved), true);
        return InteractionResult.CONSUME;
    }

    @Override
    public boolean isBarVisible(ItemStack stack) {
        return filled;
    }

    @Override
    public int getBarWidth(ItemStack stack) {
        return Math.max(1, Math.round(13.0F * Fuel.amount(stack) / Fuel.FULL));
    }

    @Override
    public int getBarColor(ItemStack stack) {
        return 0xE2A324;
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> lines, TooltipFlag flag) {
        if (filled) {
            lines.add(Component.translatable("tooltip.deadmeridian.fuel.amount", Fuel.amount(stack)).withStyle(ChatFormatting.GOLD));
        }
        lines.add(Component.translatable("tooltip.deadmeridian.fuel.hint").withStyle(ChatFormatting.GRAY));
    }
}
