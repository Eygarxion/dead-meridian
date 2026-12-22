package com.eygarxion.deadmeridian.network;

import com.eygarxion.deadmeridian.DeadMeridian;
import io.netty.buffer.ByteBuf;
import net.minecraft.client.Minecraft;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.network.handling.IPayloadContext;


public record TurretTracer(Vec3 from, Vec3 to, boolean heavy) implements CustomPacketPayload {
    public static final Type<TurretTracer> TYPE = new Type<>(DeadMeridian.id("turret_tracer"));
    private static final StreamCodec<ByteBuf, Vec3> VEC = StreamCodec.composite(
            ByteBufCodecs.DOUBLE, Vec3::x, ByteBufCodecs.DOUBLE, Vec3::y, ByteBufCodecs.DOUBLE, Vec3::z, Vec3::new);
    public static final StreamCodec<ByteBuf, TurretTracer> STREAM_CODEC = StreamCodec.composite(
            VEC, TurretTracer::from, VEC, TurretTracer::to, ByteBufCodecs.BOOL, TurretTracer::heavy, TurretTracer::new);

    @Override
    public Type<TurretTracer> type() {
        return TYPE;
    }

    public static void handle(TurretTracer payload, IPayloadContext context) {
        context.enqueueWork(() -> Client.draw(payload));
    }

    private static final class Client {
        static void draw(TurretTracer payload) {
            Level level = Minecraft.getInstance().level;
            if (level == null) {
                return;
            }
            Vec3 from = payload.from();
            Vec3 delta = payload.to().subtract(from);
            double length = delta.length();
            if (length < 0.5) {
                return;
            }
            Vec3 dir = delta.scale(1.0 / length);
            double step = payload.heavy() ? 1.2 : 1.6;
            for (double d = 1.5; d < length; d += step) {
                Vec3 at = from.add(dir.scale(d));
                level.addParticle(ParticleTypes.CRIT, at.x, at.y, at.z, dir.x * 0.2, dir.y * 0.2, dir.z * 0.2);
            }
            level.addParticle(ParticleTypes.FLAME, from.x, from.y, from.z, 0.0, 0.0, 0.0);
            for (int i = 0; i < (payload.heavy() ? 4 : 2); i++) {
                level.addParticle(ParticleTypes.SMOKE, from.x, from.y, from.z, dir.x * 0.05, 0.02, dir.z * 0.05);
            }
        }
    }
}
