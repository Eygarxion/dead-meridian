package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record MotorcycleWheelie(boolean lifted) implements CustomPacketPayload {
    public static final Type<MotorcycleWheelie> TYPE = new Type<>(DeadMeridian.id("motorcycle_wheelie"));
    public static final StreamCodec<ByteBuf, MotorcycleWheelie> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.BOOL, MotorcycleWheelie::lifted,
            MotorcycleWheelie::new);

    @Override
    public Type<MotorcycleWheelie> type() {
        return TYPE;
    }

    public static void handle(MotorcycleWheelie payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player().getVehicle() instanceof Motorcycle bike && bike.getControllingPassenger() == context.player()) {
                bike.wheelie(payload.lifted() && bike.engine());
            }
        });
    }
}
