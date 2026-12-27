package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

public record TowerTremor(float strength, int ticks) implements CustomPacketPayload {
    public static final Type<TowerTremor> TYPE = new Type<>(DeadMeridian.id("tower_tremor"));
    public static final StreamCodec<ByteBuf, TowerTremor> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.FLOAT, TowerTremor::strength,
            ByteBufCodecs.VAR_INT, TowerTremor::ticks, TowerTremor::new);

    @Override
    public Type<TowerTremor> type() {
        return TYPE;
    }
}
