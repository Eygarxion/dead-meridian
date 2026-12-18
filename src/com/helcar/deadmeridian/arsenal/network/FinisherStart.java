package com.helcar.deadmeridian.arsenal.network;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;


public record FinisherStart(int player, int target, byte clip, byte reaction) implements CustomPacketPayload {
    public static final Type<FinisherStart> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "finisher_start"));
    public static final StreamCodec<ByteBuf, FinisherStart> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, FinisherStart::player,
            ByteBufCodecs.VAR_INT, FinisherStart::target,
            ByteBufCodecs.BYTE, FinisherStart::clip,
            ByteBufCodecs.BYTE, FinisherStart::reaction,
            FinisherStart::new);

    @Override
    public Type<FinisherStart> type() {
        return TYPE;
    }
}
