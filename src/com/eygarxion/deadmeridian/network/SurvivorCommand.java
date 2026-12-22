package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Survivor;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record SurvivorCommand(int entity, byte action) implements CustomPacketPayload {
    public static final Type<SurvivorCommand> TYPE = new Type<>(DeadMeridian.id("survivor_command"));
    public static final StreamCodec<ByteBuf, SurvivorCommand> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, SurvivorCommand::entity,
            ByteBufCodecs.BYTE, SurvivorCommand::action,
            SurvivorCommand::new);

    @Override
    public Type<SurvivorCommand> type() {
        return TYPE;
    }

    public static void handle(SurvivorCommand payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player && player.level().getEntity(payload.entity()) instanceof Survivor survivor) {
                survivor.command(player, payload.action());
            }
        });
    }
}
