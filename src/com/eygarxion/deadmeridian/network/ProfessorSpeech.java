package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record ProfessorSpeech(int entity, String key) implements CustomPacketPayload {
    public static final Type<ProfessorSpeech> TYPE = new Type<>(DeadMeridian.id("professor_speech"));
    public static final StreamCodec<ByteBuf, ProfessorSpeech> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ProfessorSpeech::entity,
            ByteBufCodecs.STRING_UTF8, ProfessorSpeech::key,
            ProfessorSpeech::new);

    @Override
    public Type<ProfessorSpeech> type() {
        return TYPE;
    }
}
