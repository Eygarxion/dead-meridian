package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.block.MonitorBlockEntity;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

import java.util.List;

public class CameraLinkerItem extends Item {
    public static final double MAX_RANGE = 48.0;
    private static final String CAMERA = "camera";
    private static final String DIMENSION = "dimension";

    public CameraLinkerItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        Player player = context.getPlayer();
        ItemStack stack = context.getItemInHand();
        boolean camera = level.getBlockState(pos).is(ModBlocks.SECURITY_CAMERA.get());
        boolean monitor = level.getBlockState(pos).is(ModBlocks.COMPUTER_MONITOR.get());
        if (!camera && !monitor) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide || player == null) {
            return InteractionResult.SUCCESS;
        }
        if (camera) {
            CompoundTag tag = new CompoundTag();
            tag.putLong(CAMERA, pos.asLong());
            tag.putString(DIMENSION, level.dimension().location().toString());
            stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
            tell(player, Component.translatable("message.deadmeridian.camera.read", pos.getX(), pos.getY(), pos.getZ()), level, pos, 1.6F);
            return InteractionResult.SUCCESS;
        }
        if (!(level.getBlockEntity(pos) instanceof MonitorBlockEntity screen)) {
            return InteractionResult.PASS;
        }
        if (player.isShiftKeyDown()) {
            screen.clear();
            tell(player, Component.translatable("message.deadmeridian.camera.cleared"), level, pos, 0.8F);
            return InteractionResult.SUCCESS;
        }
        BlockPos stored = storedCamera(stack, level);
        if (stored == null) {
            tell(player, Component.translatable("message.deadmeridian.camera.none"), level, pos, 0.6F);
        } else if (!level.getBlockState(stored).is(ModBlocks.SECURITY_CAMERA.get())) {
            stack.remove(DataComponents.CUSTOM_DATA);
            tell(player, Component.translatable("message.deadmeridian.camera.lost"), level, pos, 0.6F);
        } else if (stored.distSqr(pos) > MAX_RANGE * MAX_RANGE) {
            tell(player, Component.translatable("message.deadmeridian.camera.far", (int) MAX_RANGE), level, pos, 0.6F);
        } else if (screen.isLinked(stored)) {
            tell(player, Component.translatable("message.deadmeridian.camera.already"), level, pos, 0.6F);
        } else if (screen.isFull()) {
            tell(player, Component.translatable("message.deadmeridian.camera.full", MonitorBlockEntity.MAX_CAMERAS), level, pos, 0.6F);
        } else {
            int count = screen.link(stored);
            stack.remove(DataComponents.CUSTOM_DATA);
            tell(player, Component.translatable("message.deadmeridian.camera.linked", count, MonitorBlockEntity.MAX_CAMERAS), level, pos, 2.0F);
        }
        return InteractionResult.SUCCESS;
    }

    private static void tell(Player player, Component message, Level level, BlockPos pos, float pitch) {
        player.displayClientMessage(message, true);
        level.playSound(null, pos, SoundEvents.NOTE_BLOCK_BIT.value(), SoundSource.PLAYERS, 0.5F, pitch);
    }

    private static BlockPos storedCamera(ItemStack stack, Level level) {
        CompoundTag tag = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        if (!tag.contains(CAMERA) || !level.dimension().location().toString().equals(tag.getString(DIMENSION))) {
            return null;
        }
        return BlockPos.of(tag.getLong(CAMERA));
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag().contains(CAMERA);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.deadmeridian.camera_linker").withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("tooltip.deadmeridian.camera_linker.clear").withStyle(ChatFormatting.DARK_GRAY));
        CompoundTag tag = stack.getOrDefault(DataComponents.CUSTOM_DATA, CustomData.EMPTY).copyTag();
        if (tag.contains(CAMERA)) {
            BlockPos pos = BlockPos.of(tag.getLong(CAMERA));
            tooltip.add(Component.translatable("tooltip.deadmeridian.camera_linker.stored", pos.getX(), pos.getY(), pos.getZ())
                    .withStyle(ChatFormatting.GREEN));
        }
    }
}
