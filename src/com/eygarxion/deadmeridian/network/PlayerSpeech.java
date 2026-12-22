package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record PlayerSpeech(int entity, String key) implements CustomPacketPayload {
    public static final Type<PlayerSpeech> TYPE = new Type<>(DeadMeridian.id("player_speech"));
    public static final StreamCodec<ByteBuf, PlayerSpeech> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, PlayerSpeech::entity,
            ByteBufCodecs.STRING_UTF8, PlayerSpeech::key,
            PlayerSpeech::new);

    @Override
    public Type<PlayerSpeech> type() {
        return TYPE;
    }
}
