package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.StarterKits;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record KitChoice(byte value) implements CustomPacketPayload {
    public static final Type<KitChoice> TYPE = new Type<>(DeadMeridian.id("kit_choice"));
    public static final StreamCodec<ByteBuf, KitChoice> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BYTE, KitChoice::value, KitChoice::new);

    @Override
    public Type<KitChoice> type() {
        return TYPE;
    }

    public static void handle(KitChoice payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player) {
                StarterKits.choose(player, payload.value());
            }
        });
    }
}
