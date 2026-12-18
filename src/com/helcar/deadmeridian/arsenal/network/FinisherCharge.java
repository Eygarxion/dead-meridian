package com.helcar.deadmeridian.arsenal.network;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;


public record FinisherCharge(int need) implements CustomPacketPayload {
    public static final Type<FinisherCharge> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "finisher_charge"));
    public static final StreamCodec<ByteBuf, FinisherCharge> STREAM_CODEC = ByteBufCodecs.VAR_INT.map(FinisherCharge::new, FinisherCharge::need);

    @Override
    public Type<FinisherCharge> type() {
        return TYPE;
    }
}
