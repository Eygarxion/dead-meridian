package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

public record GenderPrompt(byte current) implements CustomPacketPayload {
    public static final Type<GenderPrompt> TYPE = new Type<>(DeadMeridian.id("gender_prompt"));
    public static final StreamCodec<ByteBuf, GenderPrompt> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BYTE, GenderPrompt::current,
            GenderPrompt::new);

    @Override
    public Type<GenderPrompt> type() {
        return TYPE;
    }
}
