package com.helcar.deadmeridian.arsenal.parkour;

import com.helcar.deadmeridian.arsenal.network.LeanSync;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class Lean {
    public static final double REACH = 0.55;
    private static final double MARGIN = 0.12;
    private static final ResourceLocation GUN = ResourceLocation.fromNamespaceAndPath("tacz", "modern_kinetic_gun");
    private static final Map<UUID, Byte> SIDES = new ConcurrentHashMap<>();

    private Lean() {
    }

    public static boolean holdsGun(Player player) {
        return GUN.equals(BuiltInRegistries.ITEM.getKey(player.getMainHandItem().getItem()));
    }

    public static boolean allowed(Player player) {
        return player.isAlive() && !player.isSpectator() && !player.isPassenger() && !player.isSwimming() && !player.onClimbable()
                && holdsGun(player);
    }

    public static byte side(Player player) {
        return SIDES.getOrDefault(player.getUUID(), (byte) 0);
    }

    public static void set(ServerPlayer player, byte side) {
        byte next = (byte) Mth.clamp(side, -1, 1);
        if (next != 0 && !(player.isShiftKeyDown() && allowed(player))) {
            next = 0;
        }
        byte old = side(player);
        if (old == next) {
            return;
        }
        if (next == 0) {
            SIDES.remove(player.getUUID());
        } else {
            SIDES.put(player.getUUID(), next);
        }
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new LeanSync(player.getId(), next));
    }

    public static Vec3 right(float yaw) {
        float rad = yaw * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.cos(rad), 0.0, -Mth.sin(rad));
    }

    public static Vec3 offset(Player player, Vec3 eye, float yaw, double amount) {
        Vec3 target = eye.add(right(yaw).scale(amount * REACH));
        BlockHitResult hit = player.level().clip(new ClipContext(eye, target, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (hit.getType() == HitResult.Type.MISS) {
            return target;
        }
        double reach = Math.max(0.0, hit.getLocation().distanceTo(eye) - MARGIN);
        return eye.add(target.subtract(eye).normalize().scale(reach));
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (event.getEntity() instanceof ServerPlayer player && side(player) != 0 && !(player.isShiftKeyDown() && allowed(player))) {
            set(player, (byte) 0);
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        SIDES.remove(event.getEntity().getUUID());
    }
}
