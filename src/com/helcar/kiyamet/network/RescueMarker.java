package com.helcar.kiyamet.network;

import com.helcar.kiyamet.Kiyamet;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record RescueMarker(int id, BlockPos pos, boolean active) implements CustomPacketPayload {
    public static final Type<RescueMarker> TYPE = new Type<>(Kiyamet.id("rescue_marker"));
    public static final StreamCodec<ByteBuf, RescueMarker> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, RescueMarker::id,
            BlockPos.STREAM_CODEC, RescueMarker::pos,
            ByteBufCodecs.BOOL, RescueMarker::active,
            RescueMarker::new);

    @Override
    public Type<RescueMarker> type() {
        return TYPE;
    }
}
