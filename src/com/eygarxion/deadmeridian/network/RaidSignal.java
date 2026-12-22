package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record RaidSignal(byte phase) implements CustomPacketPayload {
    public static final byte START = 0;
    public static final byte END = 1;
    public static final Type<RaidSignal> TYPE = new Type<>(DeadMeridian.id("raid_signal"));
    public static final StreamCodec<ByteBuf, RaidSignal> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BYTE, RaidSignal::phase, RaidSignal::new);

    @Override
    public Type<RaidSignal> type() {
        return TYPE;
    }
}
