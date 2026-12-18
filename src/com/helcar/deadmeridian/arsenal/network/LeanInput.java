package com.helcar.deadmeridian.arsenal.network;

import com.helcar.deadmeridian.arsenal.parkour.Lean;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;

public record LeanInput(byte side) implements CustomPacketPayload {
    public static final Type<LeanInput> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("deadmeridian", "lean_input"));
    public static final StreamCodec<ByteBuf, LeanInput> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BYTE, LeanInput::side, LeanInput::new);

    public static void handle(LeanInput payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player) {
                Lean.set(player, payload.side());
            }
        });
    }

    @Override
    public Type<LeanInput> type() {
        return TYPE;
    }
}
