package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record SurvivorSpeech(int entity, byte voice, String key, float volume) implements CustomPacketPayload {
    public static final Type<SurvivorSpeech> TYPE = new Type<>(DeadMeridian.id("survivor_speech"));
    public static final StreamCodec<ByteBuf, SurvivorSpeech> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, SurvivorSpeech::entity,
            ByteBufCodecs.BYTE, SurvivorSpeech::voice,
            ByteBufCodecs.STRING_UTF8, SurvivorSpeech::key,
            ByteBufCodecs.FLOAT, SurvivorSpeech::volume,
            SurvivorSpeech::new);

    @Override
    public Type<SurvivorSpeech> type() {
        return TYPE;
    }
}
