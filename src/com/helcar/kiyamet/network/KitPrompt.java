package com.helcar.kiyamet.network;

import com.helcar.kiyamet.Kiyamet;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record KitPrompt(byte value) implements CustomPacketPayload {
    public static final Type<KitPrompt> TYPE = new Type<>(Kiyamet.id("kit_prompt"));
    public static final StreamCodec<ByteBuf, KitPrompt> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BYTE, KitPrompt::value, KitPrompt::new);

    @Override
    public Type<KitPrompt> type() {
        return TYPE;
    }
}
