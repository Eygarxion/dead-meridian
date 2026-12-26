package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

public record FinisherStart(int player, int target, byte clip, double x, double y, double z, float yaw, float gap,
        float rise) implements CustomPacketPayload {
    public static final Type<FinisherStart> TYPE = new Type<>(DeadMeridian.id("finisher_start"));
    public static final StreamCodec<FriendlyByteBuf, FinisherStart> STREAM_CODEC = CustomPacketPayload.codec(FinisherStart::write,
            FinisherStart::new);

    private FinisherStart(FriendlyByteBuf in) {
        this(in.readVarInt(), in.readVarInt(), in.readByte(), in.readDouble(), in.readDouble(), in.readDouble(), in.readFloat(), in.readFloat(),
                in.readFloat());
    }

    private void write(FriendlyByteBuf out) {
        out.writeVarInt(player);
        out.writeVarInt(target);
        out.writeByte(clip);
        out.writeDouble(x);
        out.writeDouble(y);
        out.writeDouble(z);
        out.writeFloat(yaw);
        out.writeFloat(gap);
        out.writeFloat(rise);
    }

    @Override
    public Type<FinisherStart> type() {
        return TYPE;
    }
}
