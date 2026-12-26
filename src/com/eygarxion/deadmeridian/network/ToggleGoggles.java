package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.item.NightVisionGogglesItem;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.handling.IPayloadContext;

public record ToggleGoggles() implements CustomPacketPayload {
    public static final ToggleGoggles INSTANCE = new ToggleGoggles();
    public static final Type<ToggleGoggles> TYPE = new Type<>(DeadMeridian.id("toggle_goggles"));
    public static final StreamCodec<ByteBuf, ToggleGoggles> STREAM_CODEC = StreamCodec.unit(INSTANCE);

    @Override
    public Type<ToggleGoggles> type() {
        return TYPE;
    }

    public static void handle(ToggleGoggles payload, IPayloadContext context) {
        Player player = context.player();
        AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
        for (int i = 0; i < slots.getSlots(); i++) {
            ItemStack stack = slots.getStackInSlot(i);
            if (stack.is(ModItems.NIGHT_VISION_GOGGLES.get())) {
                ItemStack toggled = stack.copy();
                NightVisionGogglesItem.toggle(toggled);
                slots.setStackInSlot(i, toggled);
                player.level().playSound(null, player.blockPosition(), SoundEvents.ARMOR_EQUIP_IRON.value(), SoundSource.PLAYERS, 0.6F,
                        NightVisionGogglesItem.isDown(toggled) ? 1.4F : 1.1F);
                player.displayClientMessage(Component.translatable(NightVisionGogglesItem.isDown(toggled) ? "message.deadmeridian.goggles.down"
                        : "message.deadmeridian.goggles.up"), true);
                return;
            }
        }
        player.displayClientMessage(Component.translatable("message.deadmeridian.goggles.missing"), true);
    }
}
