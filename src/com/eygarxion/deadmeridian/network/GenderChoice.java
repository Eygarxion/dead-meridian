package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.world.Genders;
import com.eygarxion.deadmeridian.world.StarterKits;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;

public record GenderChoice(byte gender) implements CustomPacketPayload {
    public static final Type<GenderChoice> TYPE = new Type<>(DeadMeridian.id("gender_choice"));
    public static final StreamCodec<ByteBuf, GenderChoice> STREAM_CODEC = StreamCodec.composite(ByteBufCodecs.BYTE, GenderChoice::gender,
            GenderChoice::new);

    @Override
    public Type<GenderChoice> type() {
        return TYPE;
    }

    public static void handle(GenderChoice payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player) {
                Genders.set(player, payload.gender());
                StarterKits.ask(player);
            }
        });
    }
}
