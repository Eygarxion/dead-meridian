package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.ToggleGoggles;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.network.PacketDistributor;

import java.util.HashMap;
import java.util.Map;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class GogglesAnimation {
    public static final int LENGTH = 14;
    public static final int FLIP = 7;

    private static final Map<Integer, Anim> PLAYING = new HashMap<>();
    private static final Map<Integer, Boolean> SEEN = new HashMap<>();
    private static long sendAt = -1L;

    private GogglesAnimation() {
    }

    public static void press(Minecraft minecraft) {
        Player player = minecraft.player;
        if (player == null || minecraft.level == null || sendAt >= 0 || PLAYING.containsKey(player.getId())) {
            return;
        }
        if (player.getData(ModAttachments.ACCESSORIES).find(ModItems.NIGHT_VISION_GOGGLES.get()).isEmpty()) {
            PacketDistributor.sendToServer(ToggleGoggles.INSTANCE);
            return;
        }
        long now = minecraft.level.getGameTime();
        PLAYING.put(player.getId(), new Anim(now, !AccessoryClient.gogglesDown(player)));
        sendAt = now + FLIP - 1;
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null || minecraft.player == null) {
            PLAYING.clear();
            SEEN.clear();
            sendAt = -1L;
            return;
        }
        long now = minecraft.level.getGameTime();
        if (sendAt >= 0 && now >= sendAt) {
            sendAt = -1L;
            PacketDistributor.sendToServer(ToggleGoggles.INSTANCE);
        }
        PLAYING.entrySet().removeIf(entry -> now - entry.getValue().start > LENGTH);
        for (Player player : minecraft.level.players()) {
            boolean down = AccessoryClient.gogglesDown(player);
            Boolean before = SEEN.put(player.getId(), down);
            if (before != null && before != down && !PLAYING.containsKey(player.getId()) && player != minecraft.player) {
                PLAYING.put(player.getId(), new Anim(now - FLIP, down));
            }
        }
        SEEN.keySet().removeIf(id -> minecraft.level.getEntity(id) == null);
    }

    private static float time(Player player, Anim anim, float partialTick) {
        return (float) (player.level().getGameTime() - anim.start) + partialTick;
    }

    private static float[] frame(Player player, float partialTick) {
        Anim anim = PLAYING.get(player.getId());
        if (anim == null) {
            return null;
        }
        float t = time(player, anim, partialTick);
        if (t < 0.0F || t > LENGTH) {
            return null;
        }
        float[][] keys = anim.down
                ? new float[][]{{0, -168, 28, -4}, {4, -168, 28, -4}, {6, -165, 28, -2}, {9, -128, 30, 6}, {11, -120, 28, 4}}
                : new float[][]{{0, -128, 30, 4}, {4, -128, 30, 4}, {6, -130, 30, 2}, {9, -172, 26, -6}, {11, -168, 26, -4}};
        float[] at = sample(keys, t);
        float weight = t < 4.0F ? smooth(t / 4.0F) : t > 10.0F ? smooth(1.0F - (t - 10.0F) / 4.0F) : 1.0F;
        return new float[]{at[0], at[1], at[2], weight};
    }

    private static float[] sample(float[][] keys, float t) {
        if (t <= keys[0][0]) {
            return new float[]{keys[0][1], keys[0][2], keys[0][3]};
        }
        for (int i = 0; i < keys.length - 1; i++) {
            if (t <= keys[i + 1][0]) {
                float f = smooth((t - keys[i][0]) / (keys[i + 1][0] - keys[i][0]));
                return new float[]{Mth.lerp(f, keys[i][1], keys[i + 1][1]), Mth.lerp(f, keys[i][2], keys[i + 1][2]),
                        Mth.lerp(f, keys[i][3], keys[i + 1][3])};
            }
        }
        float[] last = keys[keys.length - 1];
        return new float[]{last[1], last[2], last[3]};
    }

    private static float smooth(float t) {
        t = Mth.clamp(t, 0.0F, 1.0F);
        return t * t * (3.0F - 2.0F * t);
    }

    public static void pose(PlayerModel<?> model, Player player) {
        float[] frame = frame(player, Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(true));
        if (frame == null) {
            return;
        }
        float rad = Mth.DEG_TO_RAD;
        set(model.leftArm, frame[0] * rad, 0.0F, frame[1] * rad, frame[3]);
        model.head.xRot = Mth.lerp(frame[3], model.head.xRot, model.head.xRot + frame[2] * rad);
        model.leftSleeve.copyFrom(model.leftArm);
        model.hat.copyFrom(model.head);
    }

    private static void set(ModelPart part, float x, float y, float z, float weight) {
        part.xRot = Mth.lerp(weight, part.xRot, x);
        part.yRot = Mth.lerp(weight, part.yRot, y);
        part.zRot = Mth.lerp(weight, part.zRot, z);
    }

    @SubscribeEvent
    public static void onHand(RenderHandEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null) {
            return;
        }
        Anim anim = PLAYING.get(minecraft.player.getId());
        if (anim == null) {
            return;
        }
        if (event.getHand() == InteractionHand.OFF_HAND) {
            event.setCanceled(true);
            return;
        }
        float t = time(minecraft.player, anim, event.getPartialTick());
        if (t < 0.0F || t > LENGTH) {
            return;
        }
        float[][] keys = anim.down
                ? new float[][]{{0, 0, 0, 0}, {4, 1, 0, 0}, {6, 1, 0, 0}, {9, 0.55F, 0, 0}, {13, 0, 0, 0}}
                : new float[][]{{0, 0, 0, 0}, {4, 0.6F, 0, 0}, {6, 0.6F, 0, 0}, {9, 1.05F, 0, 0}, {13, 0, 0, 0}};
        float raise = sample(keys, t)[0];
        if (raise <= 0.01F) {
            return;
        }
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.translate(-0.42F + 0.22F * raise, -1.25F + 1.45F * raise, -0.62F);
        pose.mulPose(Axis.ZP.rotationDegrees(-12.0F * raise));
        pose.mulPose(Axis.YP.rotationDegrees(-45.0F));
        pose.translate(1.0F, 3.6F, 3.5F);
        pose.mulPose(Axis.ZP.rotationDegrees(-120.0F));
        pose.mulPose(Axis.XP.rotationDegrees(200.0F));
        pose.mulPose(Axis.YP.rotationDegrees(135.0F));
        pose.translate(-5.6F, 0.0F, 0.0F);
        if (minecraft.getEntityRenderDispatcher().getRenderer(minecraft.player) instanceof PlayerRenderer renderer) {
            renderer.renderLeftHand(pose, event.getMultiBufferSource(), event.getPackedLight(), minecraft.player);
        }
        pose.popPose();
    }

    public static void renderFade(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.player == null || !minecraft.options.getCameraType().isFirstPerson()) {
            return;
        }
        Anim anim = PLAYING.get(minecraft.player.getId());
        if (anim == null) {
            return;
        }
        float t = time(minecraft.player, anim, delta.getGameTimeDeltaPartialTick(true));
        float dark = Mth.clamp(1.0F - Math.abs(t - FLIP) / 2.5F, 0.0F, 1.0F) * 0.8F;
        if (dark > 0.01F) {
            graphics.fill(0, 0, graphics.guiWidth(), graphics.guiHeight(), (int) (dark * 255.0F) << 24);
        }
    }

    private record Anim(long start, boolean down) {
    }
}
