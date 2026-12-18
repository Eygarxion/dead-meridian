package com.helcar.deadmeridian.arsenal.network;

import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;


public record ParkourAnim(int entity, byte move, float speed) implements CustomPacketPayload {
    public static final Type<ParkourAnim> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "parkour_anim"));
    public static final StreamCodec<ByteBuf, ParkourAnim> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ParkourAnim::entity,
            ByteBufCodecs.BYTE, ParkourAnim::move,
            ByteBufCodecs.FLOAT, ParkourAnim::speed,
            ParkourAnim::new);

    @Override
    public Type<ParkourAnim> type() {
        return TYPE;
    }
}
