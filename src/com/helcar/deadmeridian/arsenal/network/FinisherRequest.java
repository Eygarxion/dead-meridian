package com.helcar.deadmeridian.arsenal.network;

import com.helcar.deadmeridian.arsenal.finisher.FinisherServer;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record FinisherRequest(int target) implements CustomPacketPayload {
    public static final Type<FinisherRequest> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "finisher_request"));
    public static final StreamCodec<ByteBuf, FinisherRequest> STREAM_CODEC = ByteBufCodecs.VAR_INT.map(FinisherRequest::new, FinisherRequest::target);

    public static void handle(FinisherRequest payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player) {
                FinisherServer.request(player, payload.target());
            }
        });
    }

    @Override
    public Type<FinisherRequest> type() {
        return TYPE;
    }
}
