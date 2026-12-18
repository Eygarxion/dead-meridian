package com.helcar.deadmeridian.arsenal.network;

import com.helcar.deadmeridian.arsenal.parkour.ParkourServer;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record ParkourAction(byte move, float speed) implements CustomPacketPayload {
    public static final Type<ParkourAction> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "parkour_action"));
    public static final StreamCodec<ByteBuf, ParkourAction> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.BYTE, ParkourAction::move,
            ByteBufCodecs.FLOAT, ParkourAction::speed,
            ParkourAction::new);

    public static void handle(ParkourAction payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player) {
                ParkourServer.apply(player, payload.move(), payload.speed());
            }
        });
    }

    @Override
    public Type<ParkourAction> type() {
        return TYPE;
    }
}
