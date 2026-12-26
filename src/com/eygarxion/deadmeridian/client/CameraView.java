package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.MonitorBlockEntity;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import net.minecraft.client.CameraType;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.LayeredDraw;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.resources.sounds.TickableSoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Marker;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.MovementInputUpdateEvent;
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.sound.PlaySoundEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;

import java.util.List;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class CameraView implements LayeredDraw.Layer {
    public static final ResourceLocation LAYER = DeadMeridian.id("camera_view");
    private static final float MAX_PAN_YAW = 50.0F;
    private static final float TILT = 22.5F;
    private static final double LEAVE_DISTANCE = 6.0;
    private static final int SWITCH_STATIC_TICKS = 6;
    private static boolean active;
    private static BlockPos monitor;
    private static List<BlockPos> cameras = List.of();
    private static int index;
    private static int switchTicks;
    private static Marker eye;
    private static Direction facing = Direction.NORTH;
    private static float savedYaw;
    private static float savedPitch;
    private static final float CAMERA_VOLUME = 0.35F;
    private static float panYaw;
    private static float panPitch;
    private static CameraType savedType;

    public static void start(BlockPos monitorPos, List<BlockPos> linked) {
        Minecraft minecraft = Minecraft.getInstance();
        if (active || minecraft.player == null || minecraft.level == null || linked.isEmpty()) {
            return;
        }
        monitor = monitorPos;
        cameras = linked;
        index = 0;
        panYaw = 0.0F;
        panPitch = 0.0F;
        savedYaw = minecraft.player.getYRot();
        savedPitch = minecraft.player.getXRot();
        savedType = minecraft.options.getCameraType();
        minecraft.options.setCameraType(CameraType.FIRST_PERSON);
        eye = new Marker(EntityType.MARKER, minecraft.level);
        active = true;
        switchTicks = SWITCH_STATIC_TICKS;
        place(true);
        minecraft.setCameraEntity(eye);
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1.4F));
    }

    public static void stop() {
        Minecraft minecraft = Minecraft.getInstance();
        active = false;
        eye = null;
        if (minecraft.player != null) {
            minecraft.setCameraEntity(minecraft.player);
            minecraft.player.setYRot(savedYaw);
            minecraft.player.setXRot(savedPitch);
        }
        if (savedType != null) {
            minecraft.options.setCameraType(savedType);
        }
    }

    private static boolean signal() {
        Minecraft minecraft = Minecraft.getInstance();
        BlockPos pos = cameras.get(index);
        return switchTicks <= 0 && minecraft.level != null && minecraft.level.isLoaded(pos)
                && minecraft.level.getBlockState(pos).is(ModBlocks.SECURITY_CAMERA.get());
    }

    private static void place(boolean snap) {
        Minecraft minecraft = Minecraft.getInstance();
        BlockPos pos = cameras.get(index);
        BlockState state = minecraft.level.getBlockState(pos);
        if (state.is(ModBlocks.SECURITY_CAMERA.get())) {
            facing = state.getValue(HorizontalDirectionalBlock.FACING);
        }
        Vec3 point = Vec3.atCenterOf(pos).add(facing.getStepX() * 0.45, -0.17, facing.getStepZ() * 0.45);
        float yaw = facing.toYRot() + panYaw;
        float pitch = TILT + panPitch;
        if (snap) {
            eye.setPos(point);
            eye.xo = point.x;
            eye.yo = point.y;
            eye.zo = point.z;
            eye.setYRot(yaw);
            eye.setXRot(pitch);
            eye.yRotO = yaw;
            eye.xRotO = pitch;
            return;
        }
        eye.xo = eye.getX();
        eye.yo = eye.getY();
        eye.zo = eye.getZ();
        eye.yRotO = eye.getYRot();
        eye.xRotO = eye.getXRot();
        eye.setPos(point);
        eye.setYRot(yaw);
        eye.setXRot(pitch);
    }

    private static void switchBy(int step) {
        index = Math.floorMod(index + step, cameras.size());
        panYaw = 0.0F;
        panPitch = 0.0F;
        switchTicks = SWITCH_STATIC_TICKS;
        place(true);
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1.8F));
    }

    @SubscribeEvent
    public static void onSound(PlaySoundEvent event) {
        SoundInstance sound = event.getSound();
        if (active && sound != null && !(sound instanceof TickableSoundInstance) && !sound.isRelative()
                && sound.getSource() != SoundSource.MASTER && sound.getSource() != SoundSource.MUSIC && sound.getSource() != SoundSource.VOICE) {
            event.setSound(new QuietSound(sound, CAMERA_VOLUME));
        }
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        if (!active) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null || minecraft.level == null || eye == null || eye.level() != minecraft.level || !player.isAlive() || player.hurtTime > 0
                || player.distanceToSqr(Vec3.atCenterOf(monitor)) > LEAVE_DISTANCE * LEAVE_DISTANCE
                || !(minecraft.level.getBlockEntity(monitor) instanceof MonitorBlockEntity screen) || screen.cameras().isEmpty()) {
            stop();
            return;
        }
        if (minecraft.options.keyShift.isDown()) {
            stop();
            return;
        }
        cameras = screen.cameras();
        index = Math.min(index, cameras.size() - 1);
        while (minecraft.options.keyLeft.consumeClick()) {
            switchBy(-1);
        }
        while (minecraft.options.keyRight.consumeClick()) {
            switchBy(1);
        }
        panYaw = Mth.clamp(panYaw + Mth.wrapDegrees(player.getYRot() - savedYaw), -MAX_PAN_YAW, MAX_PAN_YAW);
        panPitch = Mth.clamp(panPitch + player.getXRot() - savedPitch, -30.0F, 40.0F);
        player.setYRot(savedYaw);
        player.setXRot(savedPitch);
        player.yRotO = savedYaw;
        player.xRotO = savedPitch;
        if (switchTicks > 0) {
            switchTicks--;
        }
        place(false);
    }

    @SubscribeEvent
    public static void onMovementInput(MovementInputUpdateEvent event) {
        if (active) {
            event.getInput().forwardImpulse = 0.0F;
            event.getInput().leftImpulse = 0.0F;
            event.getInput().up = false;
            event.getInput().down = false;
            event.getInput().left = false;
            event.getInput().right = false;
            event.getInput().jumping = false;
            event.getInput().shiftKeyDown = false;
        }
    }

    @SubscribeEvent
    public static void onInteract(InputEvent.InteractionKeyMappingTriggered event) {
        if (active) {
            event.setSwingHand(false);
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        if (active) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onRenderLayer(RenderGuiLayerEvent.Pre event) {
        if (active && !event.getName().equals(LAYER) && !event.getName().equals(VanillaGuiLayers.CHAT)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        active = false;
        eye = null;
    }

    @Override
    public void render(GuiGraphics graphics, DeltaTracker delta) {
        if (!active) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        Font font = minecraft.font;
        int width = graphics.guiWidth();
        int height = graphics.guiHeight();
        long time = minecraft.level == null ? 0 : minecraft.level.getGameTime();
        if (signal()) {
            for (int y = 0; y < height; y += 3) {
                graphics.fill(0, y, width, y + 1, 0x1A000000);
            }
            int edge = Math.max(8, width / 30);
            graphics.fill(0, 0, width, edge, 0x55000000);
            graphics.fill(0, height - edge, width, height, 0x55000000);
            corners(graphics, width, height);
            if ((time / 10) % 2 == 0) {
                graphics.fill(12, 26, 18, 32, 0xFFE02020);
                graphics.drawString(font, "REC", 22, 25, 0xFFE02020, false);
            }
        } else {
            RandomSource random = RandomSource.create(time * 977L + System.nanoTime() / 40_000_000L);
            for (int x = 0; x < width; x += 4) {
                for (int y = 0; y < height; y += 4) {
                    int v = 40 + random.nextInt(170);
                    graphics.fill(x, y, x + 4, y + 4, 0xFF000000 | v << 16 | v << 8 | v);
                }
            }
            Component lost = Component.translatable("hud.deadmeridian.camera.no_signal");
            graphics.fill(width / 2 - font.width(lost) / 2 - 6, height / 2 - 8, width / 2 + font.width(lost) / 2 + 6, height / 2 + 8, 0xCC000000);
            graphics.drawCenteredString(font, lost, width / 2, height / 2 - 4, 0xFFFFFFFF);
        }
        graphics.drawString(font, Component.translatable("hud.deadmeridian.camera", index + 1, cameras.size()), 12, 12, 0xFFFFFFFF, true);
        long day = minecraft.level == null ? 0 : minecraft.level.getDayTime();
        long hours = (day / 1000 + 6) % 24;
        long minutes = (day % 1000) * 60 / 1000;
        String clock = String.format("%s %d  %02d:%02d", Component.translatable("hud.deadmeridian.camera.day").getString(), day / 24000 + 1, hours,
                minutes);
        graphics.drawString(font, clock, width - font.width(clock) - 12, 12, 0xFFFFFFFF, true);
        Component hint = Component.translatable("hud.deadmeridian.camera.hint", minecraft.options.keyLeft.getTranslatedKeyMessage(),
                minecraft.options.keyRight.getTranslatedKeyMessage(), minecraft.options.keyShift.getTranslatedKeyMessage());
        graphics.drawCenteredString(font, hint, width / 2, height - 20, 0xFFDDDDDD);
    }

    private static void corners(GuiGraphics graphics, int width, int height) {
        int len = 18;
        int m = 10;
        int c = 0xCCFFFFFF;
        graphics.fill(m, m + 30, m + len, m + 31, c);
        graphics.fill(m, m + 30, m + 1, m + 30 + len, c);
        graphics.fill(width - m - len, m + 30, width - m, m + 31, c);
        graphics.fill(width - m - 1, m + 30, width - m, m + 30 + len, c);
        graphics.fill(m, height - m - 30, m + len, height - m - 29, c);
        graphics.fill(m, height - m - 29 - len, m + 1, height - m - 29, c);
        graphics.fill(width - m - len, height - m - 30, width - m, height - m - 29, c);
        graphics.fill(width - m - 1, height - m - 29 - len, width - m, height - m - 29, c);
    }
}
