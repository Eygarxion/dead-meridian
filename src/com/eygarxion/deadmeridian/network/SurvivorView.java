package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record SurvivorView(int entity, String name, int trust, byte tier, int mode, String line) implements CustomPacketPayload {
    public static final Type<SurvivorView> TYPE = new Type<>(DeadMeridian.id("survivor_view"));
    public static final StreamCodec<ByteBuf, SurvivorView> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, SurvivorView::entity,
            ByteBufCodecs.STRING_UTF8, SurvivorView::name,
            ByteBufCodecs.VAR_INT, SurvivorView::trust,
            ByteBufCodecs.BYTE, SurvivorView::tier,
            ByteBufCodecs.VAR_INT, SurvivorView::mode,
            ByteBufCodecs.STRING_UTF8, SurvivorView::line,
            SurvivorView::new);

    @Override
    public Type<SurvivorView> type() {
        return TYPE;
    }
}
