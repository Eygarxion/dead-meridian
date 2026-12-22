package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.accessory.AccessoryMenu;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record OpenAccessories() implements CustomPacketPayload {
    public static final OpenAccessories INSTANCE = new OpenAccessories();
    public static final Type<OpenAccessories> TYPE = new Type<>(DeadMeridian.id("open_accessories"));
    public static final StreamCodec<ByteBuf, OpenAccessories> STREAM_CODEC = StreamCodec.unit(INSTANCE);

    @Override
    public Type<OpenAccessories> type() {
        return TYPE;
    }

    public static void handle(OpenAccessories payload, IPayloadContext context) {
        Player player = context.player();
        player.openMenu(new SimpleMenuProvider((id, inventory, owner) -> new AccessoryMenu(id, inventory, owner.getData(ModAttachments.ACCESSORIES)),
                Component.translatable("container.deadmeridian.accessories")));
    }
}
