package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record BanditSpeech(int entity, byte voice, String key, float volume) implements CustomPacketPayload {
    public static final Type<BanditSpeech> TYPE = new Type<>(DeadMeridian.id("bandit_speech"));
    public static final StreamCodec<ByteBuf, BanditSpeech> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, BanditSpeech::entity,
            ByteBufCodecs.BYTE, BanditSpeech::voice,
            ByteBufCodecs.STRING_UTF8, BanditSpeech::key,
            ByteBufCodecs.FLOAT, BanditSpeech::volume,
            BanditSpeech::new);

    @Override
    public Type<BanditSpeech> type() {
        return TYPE;
    }
}
