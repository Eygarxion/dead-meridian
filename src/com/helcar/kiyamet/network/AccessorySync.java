package com.helcar.kiyamet.network;

import com.helcar.kiyamet.Kiyamet;
import com.helcar.kiyamet.accessory.AccessorySlots;
import com.helcar.kiyamet.registry.ModAttachments;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.ArrayList;
import java.util.List;


public record AccessorySync(int entity, List<ItemStack> items) implements CustomPacketPayload {
    public static final Type<AccessorySync> TYPE = new Type<>(Kiyamet.id("accessory_sync"));
    public static final StreamCodec<RegistryFriendlyByteBuf, AccessorySync> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, AccessorySync::entity,
            ItemStack.OPTIONAL_LIST_STREAM_CODEC, AccessorySync::items,
            AccessorySync::new);

    public static AccessorySync of(Player player) {
        AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
        List<ItemStack> items = new ArrayList<>();
        for (int i = 0; i < slots.getSlots(); i++) {
            items.add(slots.getStackInSlot(i).copy());
        }
        return new AccessorySync(player.getId(), items);
    }

    public static void broadcast(ServerPlayer player) {
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, of(player));
    }

    @Override
    public Type<AccessorySync> type() {
        return TYPE;
    }
}
