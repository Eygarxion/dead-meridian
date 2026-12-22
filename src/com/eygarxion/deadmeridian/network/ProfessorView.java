package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;


public record ProfessorView(int entity, int story, boolean busy) implements CustomPacketPayload {
    public static final Type<ProfessorView> TYPE = new Type<>(DeadMeridian.id("professor_view"));
    public static final StreamCodec<ByteBuf, ProfessorView> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ProfessorView::entity,
            ByteBufCodecs.VAR_INT, ProfessorView::story,
            ByteBufCodecs.BOOL, ProfessorView::busy,
            ProfessorView::new);

    @Override
    public Type<ProfessorView> type() {
        return TYPE;
    }
}
