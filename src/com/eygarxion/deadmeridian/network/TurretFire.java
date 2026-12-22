package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.TurretBlock;
import com.eygarxion.deadmeridian.block.TurretBlockEntity;
import com.eygarxion.deadmeridian.entity.Seat;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record TurretFire(float yaw, float pitch) implements CustomPacketPayload {
    public static final Type<TurretFire> TYPE = new Type<>(DeadMeridian.id("turret_fire"));
    public static final StreamCodec<ByteBuf, TurretFire> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.FLOAT, TurretFire::yaw,
            ByteBufCodecs.FLOAT, TurretFire::pitch,
            TurretFire::new);

    @Override
    public Type<TurretFire> type() {
        return TYPE;
    }

    public static void handle(TurretFire payload, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (context.player() instanceof ServerPlayer player && player.getVehicle() instanceof Seat seat
                    && player.level().getBlockState(seat.blockPosition()).getBlock() instanceof TurretBlock
                    && player.level().getBlockEntity(seat.blockPosition()) instanceof TurretBlockEntity turret) {
                float yaw = Float.isFinite(payload.yaw()) ? payload.yaw() : player.getYRot();
                float pitch = Float.isFinite(payload.pitch()) ? Math.max(-60.0F, Math.min(35.0F, payload.pitch())) : player.getXRot();
                turret.fire(player, yaw, pitch);
            }
        });
    }
}
