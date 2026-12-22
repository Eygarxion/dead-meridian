package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record SiteMusic(boolean inside) implements CustomPacketPayload {
    public static final Type<SiteMusic> TYPE = new Type<>(DeadMeridian.id("site_music"));
    public static final StreamCodec<ByteBuf, SiteMusic> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BOOL, SiteMusic::inside, SiteMusic::new);

    @Override
    public Type<SiteMusic> type() {
        return TYPE;
    }
}
