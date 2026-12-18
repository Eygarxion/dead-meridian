package com.helcar.deadmeridian.arsenal.network;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

public record LeanSync(int entity, byte side) implements CustomPacketPayload {
    public static final Type<LeanSync> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "lean_sync"));
    public static final StreamCodec<ByteBuf, LeanSync> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, LeanSync::entity,
            ByteBufCodecs.BYTE, LeanSync::side,
            LeanSync::new);

    @Override
    public Type<LeanSync> type() {
        return TYPE;
    }
}
