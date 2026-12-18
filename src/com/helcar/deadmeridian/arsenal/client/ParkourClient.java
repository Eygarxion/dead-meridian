package com.helcar.deadmeridian.arsenal.client;

import com.helcar.deadmeridian.arsenal.Arsenal;
import com.helcar.deadmeridian.arsenal.network.ParkourAction;
import com.helcar.deadmeridian.arsenal.parkour.Ledge;
import com.helcar.deadmeridian.arsenal.parkour.Moves;
import com.helcar.deadmeridian.arsenal.parkour.ParkourLock;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;


@EventBusSubscriber(modid = Arsenal.MOD_ID, value = Dist.CLIENT)
public final class ParkourClient {
    private static final double DRAIN = 1.0 / 600.0;
    private static final double REGEN = 1.0 / 400.0;
    private static final double HANG_DRAIN = 1.0 / 400.0;
    private static final int DOUBLE_TAP = 8;

    private static double stamina = 1.0;
    private static boolean exhausted;
    private static boolean dash;
    private static int lastSprint = -100;
    private static boolean wantDash;
    private static boolean wantJump;
    private static int grabWindow;
    private static boolean wantSlide;
    private static int idle;
    private static byte move;
    private static int ticks;
    private static int duration;
    private static int airborne;
    private static double ratio = 1.0;
    private static Vec3 dir = Vec3.ZERO;
    private static double forward;
    private static double lastSpeed;
    private static double hangX;
    private static double hangY;
    private static double hangZ;
    private static double surface;
    private static Direction wall = Direction.NORTH;

    static {
        ParkourLock.client(player -> player == Minecraft.getInstance().player && (locked() || FinisherClient.active()));
    }

    private ParkourClient() {
    }

    public static double stamina() {
        return stamina;
    }

    public static boolean exhausted() {
        return exhausted;
    }

    public static boolean dashing() {
        return dash;
    }

    public static boolean locked() {
        return Moves.locks(move);
    }

    private static boolean shooting(LocalPlayer player) {
        Minecraft mc = Minecraft.getInstance();
        return mc.screen == null && mc.mouseHandler.isLeftPressed()
                && BuiltInRegistries.ITEM.getKey(player.getMainHandItem().getItem()).getNamespace().equals("tacz");
    }

    @SubscribeEvent
    public static void onKey(InputEvent.Key event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.screen != null || event.getAction() != GLFW.GLFW_PRESS) {
            return;
        }
        if (mc.options.keySprint.matches(event.getKey(), event.getScanCode())) {
            int now = mc.player.tickCount;
            if (now - lastSprint <= DOUBLE_TAP) {
                wantDash = true;
                lastSprint = -100;
            } else {
                lastSprint = now;
            }
        }
        if (mc.options.keyJump.matches(event.getKey(), event.getScanCode())) {
            wantJump = true;
        }
        if (mc.options.keyShift.matches(event.getKey(), event.getScanCode())) {
            wantSlide = true;
        }
    }

    @SubscribeEvent
    public static void onInteract(InputEvent.InteractionKeyMappingTriggered event) {
        if (locked() || FinisherClient.active()) {
            event.setCanceled(true);
            event.setSwingHand(false);
        }
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        reset();
    }

    private static void reset() {
        stamina = 1.0;
        exhausted = false;
        dash = false;
        move = 0;
        wantDash = false;
        wantJump = false;
        wantSlide = false;
    }

    private static void send(byte action) {
        PacketDistributor.sendToServer(new ParkourAction(action, (float) ratio));
        LocalPlayer player = Minecraft.getInstance().player;
        if (player != null) {
            ParkourAnimations.play(player, action, (float) ratio);
        }
    }

    private static boolean forwardHeld(LocalPlayer player) {
        return player.input.forwardImpulse > 0.1F;
    }

    private static boolean blocked(LocalPlayer player) {
        return !player.isAlive() || player.isSpectator() || player.getAbilities().flying || player.isPassenger()
                || player.isInWater() || player.isInLava() || player.isFallFlying() || player.onClimbable() || player.isSleeping();
    }

    private static boolean fed(LocalPlayer player) {
        return player.getFoodData().getFoodLevel() > 6 || player.getAbilities().mayfly;
    }

    @SubscribeEvent
    public static void onPre(PlayerTickEvent.Pre event) {
        if (!(event.getEntity() instanceof LocalPlayer player) || player != Minecraft.getInstance().player) {
            return;
        }
        ratio = Moves.ratio(player);
        if (blocked(player)) {
            if (move != 0) {
                end(player);
            }
            if (dash) {
                stopDash();
            }
            clearWants();
            return;
        }
        Vec3 motion = player.getDeltaMovement();
        lastSpeed = Math.sqrt(motion.x * motion.x + motion.z * motion.z);
        dashTick(player);
        switch (move) {
            case Moves.VAULT -> vaultTick(player);
            case Moves.SLIDE -> slideTick(player);
            case Moves.HANG -> hangInput(player);
            default -> {
                if (wantJump && !player.onGround()) {
                    grabWindow = 6;
                }
                if (grabWindow > 0 && move == 0) {
                    grabWindow = player.onGround() ? 0 : grabWindow - 1;
                    if (grabWindow > 0 || !player.onGround()) {
                        tryClimb(player);
                    }
                    if (move != 0) {
                        grabWindow = 0;
                    }
                }
                if (move == 0 && wantSlide && dash && player.onGround()) {
                    startSlide(player);
                }
            }
        }
        clearWants();
    }

    private static void clearWants() {
        wantDash = false;
        wantJump = false;
        wantSlide = false;
    }

    @SubscribeEvent
    public static void onPost(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof LocalPlayer player) || player != Minecraft.getInstance().player) {
            return;
        }
        if (move == Moves.HANG) {
            player.setPos(hangX, hangY, hangZ);
            player.setDeltaMovement(Vec3.ZERO);
            player.fallDistance = 0;
        } else if (move == Moves.CLIMB) {
            climbTick(player);
        } else if (move == 0 && dash && player.horizontalCollision && forwardHeld(player)) {
            tryVault(player);
        }
    }

    private static void dashTick(LocalPlayer player) {
        if (wantDash && !dash && !exhausted && stamina > 0.05 && forwardHeld(player) && fed(player) && player.getPose() != Pose.SWIMMING) {
            dash = true;
            idle = 0;
            send(Moves.DASH_START);
        }
        if (dash) {
            idle = forwardHeld(player) || move != 0 ? 0 : idle + 1;
            if (idle > 3 || !fed(player)) {
                stopDash();
            } else {
                stamina -= DRAIN;
                if (stamina <= 0) {
                    stamina = 0;
                    exhausted = true;
                    stopDash();
                } else if (move == 0 || move == Moves.SLIDE) {
                    if (shooting(player)) {
                        player.setSprinting(false);
                    } else if (move == 0 && !player.isSprinting()) {
                        player.setSprinting(true);
                    }
                }
            }
        } else if (move == Moves.HANG) {
            stamina = Math.max(0, stamina - HANG_DRAIN);
        } else if (stamina < 1.0) {
            stamina = Math.min(1.0, stamina + REGEN);
            if (exhausted && stamina >= 0.5) {
                exhausted = false;
            }
        }
    }

    private static void stopDash() {
        dash = false;
        send(Moves.DASH_STOP);
    }

    private static Vec3 heading(LocalPlayer player) {
        float yaw = player.getYRot() * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    private static double launch(double height) {
        double low = 0.0;
        double high = 1.4;
        for (int i = 0; i < 24; i++) {
            double mid = (low + high) / 2.0;
            double v = mid;
            double y = 0.0;
            double peak = 0.0;
            for (int t = 0; t < 40 && v > 0.0; t++) {
                y += v;
                peak = Math.max(peak, y);
                v = (v - 0.08) * 0.98;
            }
            if (peak >= height) {
                high = mid;
            } else {
                low = mid;
            }
        }
        return high;
    }

    private static void tryVault(LocalPlayer player) {
        Vec3 look = heading(player);
        double feet = player.getY();
        int bx = Mth.floor(player.getX() + look.x * 0.65);
        int bz = Mth.floor(player.getZ() + look.z * 0.65);
        double top = Ledge.surface(player.level(), bx, bz, feet, feet + 1.6);
        if (Double.isNaN(top)) {
            bx = Mth.floor(player.getX() + look.x * 0.35);
            bz = Mth.floor(player.getZ() + look.z * 0.35);
            top = Ledge.surface(player.level(), bx, bz, feet, feet + 1.6);
        }
        if (Double.isNaN(top)) {
            return;
        }
        double h = top - feet;
        if (h < 0.55 || h > 1.6 || !Ledge.clear(player.level(), bx, bz, top, 1)) {
            return;
        }
        BlockPos above = BlockPos.containing(player.getX(), feet + 2.0, player.getZ());
        for (int y = above.getY(); y <= Mth.floor(top + 1.8); y++) {
            if (!Ledge.free(player.level(), new BlockPos(above.getX(), y, above.getZ()))) {
                return;
            }
        }
        dir = look;
        forward = Math.max(lastSpeed, 0.3);
        move = Moves.VAULT;
        ticks = 0;
        duration = (int) Math.round(11 / ratio);
        player.setDeltaMovement(dir.x * forward, launch(h + 0.2), dir.z * forward);
        send(Moves.VAULT);
    }

    private static void vaultTick(LocalPlayer player) {
        ticks++;
        Vec3 motion = player.getDeltaMovement();
        player.setDeltaMovement(dir.x * forward, motion.y, dir.z * forward);
        if (ticks > duration + 6 || (ticks > 4 && player.onGround())) {
            end(player);
            if (dash) {
                player.setSprinting(true);
            }
        }
    }

    private static void tryClimb(LocalPlayer player) {
        Direction face = Direction.fromYRot(player.getYRot());
        Ledge.Grip grip = Ledge.grip(player, face);
        if (grip == null) {
            return;
        }
        wall = face;
        surface = grip.surface();
        hangX = grip.hang().x;
        hangY = grip.hang().y;
        hangZ = grip.hang().z;
        move = Moves.HANG;
        ticks = 0;
        player.setDeltaMovement(Vec3.ZERO);
        player.fallDistance = 0;
        player.setSprinting(false);
        player.playSound(SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.6F, 0.8F);
        send(Moves.HANG);
    }

    private static void hangInput(LocalPlayer player) {
        if (stamina <= 0 || player.input.forwardImpulse < -0.1F || player.input.shiftKeyDown) {
            end(player);
            player.setDeltaMovement(-wall.getStepX() * 0.12, 0, -wall.getStepZ() * 0.12);
            return;
        }
        if (forwardHeld(player)) {
            move = Moves.CLIMB;
            ticks = 0;
            duration = (int) Math.round(16 / ratio);
            send(Moves.CLIMB);
        }
    }

    private static double ease(double t) {
        t = Mth.clamp(t, 0.0, 1.0);
        return t * t * (3 - 2 * t);
    }

    private static void climbTick(LocalPlayer player) {
        ticks++;
        double p = (double) ticks / duration;
        double y = hangY + (surface + 0.01 - hangY) * ease(p / 0.6);
        double push = 0.66 * ease((p - 0.6) / 0.4);
        player.setPos(hangX + wall.getStepX() * push, y, hangZ + wall.getStepZ() * push);
        player.setDeltaMovement(Vec3.ZERO);
        player.fallDistance = 0;
        if (p >= 1.0) {
            end(player);
        }
    }

    private static void startSlide(LocalPlayer player) {
        Vec3 motion = player.getDeltaMovement();
        Vec3 flat = new Vec3(motion.x, 0, motion.z);
        dir = flat.lengthSqr() > 1.0E-4 ? flat.normalize() : heading(player);
        forward = Math.max(lastSpeed, 0.3) * 1.1;
        move = Moves.SLIDE;
        ticks = 0;
        airborne = 0;
        player.setForcedPose(Pose.SWIMMING);
        player.setSprinting(false);
        send(Moves.SLIDE);
    }

    private static void slideTick(LocalPlayer player) {
        ticks++;
        airborne = player.onGround() ? 0 : airborne + 1;
        boolean jump = wantJump && player.onGround();
        if (ticks > 40 || forward < 0.06 || player.horizontalCollision || airborne > 4 || jump) {
            end(player);
            if (jump && canStand(player)) {
                player.jumpFromGround();
            }
            return;
        }
        Vec3 motion = player.getDeltaMovement();
        player.setDeltaMovement(dir.x * forward, motion.y, dir.z * forward);
        forward *= 0.955;
    }

    private static boolean canStand(LocalPlayer player) {
        return player.level().noCollision(player, player.getDimensions(Pose.STANDING).makeBoundingBox(player.position()));
    }

    private static void end(LocalPlayer player) {
        if (move == Moves.SLIDE) {
            player.setForcedPose(null);
        }
        move = 0;
        ticks = 0;
        send(Moves.END);
    }
}
