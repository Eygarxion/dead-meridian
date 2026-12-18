package com.helcar.deadmeridian.arsenal.parkour;

import com.helcar.deadmeridian.arsenal.finisher.FinisherServer;
import com.helcar.deadmeridian.arsenal.mixin.ServerGamePacketListenerAccessor;
import com.helcar.deadmeridian.arsenal.network.ParkourAnim;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.ICancellableEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;


public final class ParkourServer {
    private static final Map<UUID, State> STATES = new HashMap<>();

    private ParkourServer() {
    }

    private static final class State {
        boolean dash;
        double lastX;
        double lastZ;
        byte move;
        int moveTicks;
        int idle;
    }

    public static boolean locked(Player player) {
        if (FinisherServer.active(player)) {
            return true;
        }
        State state = STATES.get(player.getUUID());
        return state != null && Moves.locks(state.move);
    }

    public static void apply(ServerPlayer player, byte move, float speed) {
        State state = STATES.computeIfAbsent(player.getUUID(), id -> new State());
        switch (move) {
            case Moves.DASH_START -> {
                state.dash = true;
                state.idle = 0;
                speed(player, true);
            }
            case Moves.DASH_STOP -> {
                state.dash = false;
                speed(player, false);
            }
            case Moves.END -> finish(player, state);
            default -> {
                if (move < Moves.VAULT || move > Moves.SLIDE) {
                    return;
                }
                if (state.move == Moves.SLIDE && move != Moves.SLIDE) {
                    player.setForcedPose(null);
                }
                state.move = move;
                state.moveTicks = 0;
                player.fallDistance = 0;
                if (move == Moves.SLIDE) {
                    player.setForcedPose(Pose.SWIMMING);
                }
            }
        }
        PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new ParkourAnim(player.getId(), move, speed));
    }

    private static void finish(ServerPlayer player, State state) {
        if (state.move == Moves.SLIDE) {
            player.setForcedPose(null);
        }
        state.move = 0;
        state.moveTicks = 0;
    }

    private static void speed(ServerPlayer player, boolean on) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        speed.removeModifier(Moves.DASH_SPEED);
        if (on) {
            speed.addTransientModifier(new AttributeModifier(Moves.DASH_SPEED, Moves.DASH_BONUS, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }

    private static void clear(ServerPlayer player) {
        State state = STATES.remove(player.getUUID());
        if (state != null) {
            speed(player, false);
            if (state.move == Moves.SLIDE) {
                player.setForcedPose(null);
            }
            if (state.dash || state.move != 0) {
                PacketDistributor.sendToPlayersTrackingEntityAndSelf(player, new ParkourAnim(player.getId(), Moves.END, 1.0F));
            }
        }
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        State state = STATES.get(player.getUUID());
        if (state == null) {
            return;
        }
        if (state.dash) {
            double dx = player.getX() - state.lastX;
            double dz = player.getZ() - state.lastZ;
            state.lastX = player.getX();
            state.lastZ = player.getZ();
            state.idle = player.isSprinting() || state.move != 0 || dx * dx + dz * dz > 0.01 ? 0 : state.idle + 1;
            if (state.idle > 100) {
                state.dash = false;
                speed(player, false);
            }
        }
        if (state.move != 0) {
            state.moveTicks++;
            if (state.move == Moves.HANG || state.move == Moves.CLIMB || state.move == Moves.VAULT) {
                ((ServerGamePacketListenerAccessor) player.connection).deadmeridian$setAboveGround(0);
                player.fallDistance = 0;
            }
            int limit = state.move == Moves.HANG ? 600 : 100;
            if (state.moveTicks > limit) {
                finish(player, state);
            }
        }
        if (!state.dash && state.move == 0) {
            STATES.remove(player.getUUID());
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            clear(player);
        }
    }

    @SubscribeEvent
    public static void onDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            clear(player);
        }
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            clear(player);
        }
    }

    @SubscribeEvent
    public static void onAttack(AttackEntityEvent event) {
        block(event.getEntity(), event);
    }

    @SubscribeEvent
    public static void onRightBlock(PlayerInteractEvent.RightClickBlock event) {
        block(event.getEntity(), event);
    }

    @SubscribeEvent
    public static void onRightItem(PlayerInteractEvent.RightClickItem event) {
        block(event.getEntity(), event);
    }

    @SubscribeEvent
    public static void onLeftBlock(PlayerInteractEvent.LeftClickBlock event) {
        block(event.getEntity(), event);
    }

    @SubscribeEvent
    public static void onEntityInteract(PlayerInteractEvent.EntityInteract event) {
        block(event.getEntity(), event);
    }

    private static void block(Player player, ICancellableEvent event) {
        if (!player.level().isClientSide() && locked(player)) {
            event.setCanceled(true);
        }
    }
}
