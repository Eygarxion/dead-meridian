package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record RadiationReading(float dose, boolean shielded) implements CustomPacketPayload {
    public static final Type<RadiationReading> TYPE = new Type<>(DeadMeridian.id("radiation_reading"));
    public static final StreamCodec<ByteBuf, RadiationReading> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, RadiationReading::dose,
            ByteBufCodecs.BOOL, RadiationReading::shielded,
            RadiationReading::new);

    @Override
    public Type<RadiationReading> type() {
        return TYPE;
    }
}
