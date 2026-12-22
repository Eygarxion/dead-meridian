package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.Professor;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record ProfessorCommand(int entity, byte action) implements CustomPacketPayload {
    public static final Type<ProfessorCommand> TYPE = new Type<>(DeadMeridian.id("professor_command"));
    public static final StreamCodec<ByteBuf, ProfessorCommand> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, ProfessorCommand::entity,
            ByteBufCodecs.BYTE, ProfessorCommand::action,
            ProfessorCommand::new);

    @Override
    public Type<ProfessorCommand> type() {
        return TYPE;
    }

    public static void handle(ProfessorCommand payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player && player.level().getEntity(payload.entity()) instanceof Professor professor) {
                professor.command(player, payload.action());
            }
        });
    }
}
