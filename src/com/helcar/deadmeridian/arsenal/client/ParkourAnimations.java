package com.helcar.deadmeridian.arsenal.client;

import com.helcar.deadmeridian.arsenal.Arsenal;
import com.helcar.deadmeridian.arsenal.finisher.FinisherClips;
import com.helcar.deadmeridian.arsenal.network.ParkourAnim;
import com.helcar.deadmeridian.arsenal.parkour.Moves;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;
import net.neoforged.neoforge.event.entity.EntityLeaveLevelEvent;
import org.joml.Vector3f;


public final class ParkourAnimations {
    private static final Map<Integer, Playing> PLAYING = new HashMap<>();

    public record Playing(byte move, boolean dash, float speed, float start, byte variant) {
    }

    private ParkourAnimations() {
    }

    public static void remote(ParkourAnim payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        Entity entity = mc.level.getEntity(payload.entity());
        if (entity instanceof AbstractClientPlayer player && player != mc.player) {
            play(player, payload.move(), payload.speed());
        }
    }

    public static void finisher(Player player, byte clip) {
        Playing old = PLAYING.get(player.getId());
        PLAYING.put(player.getId(), new Playing(Moves.FINISH, old != null && old.dash, 1.0F, player.tickCount, clip));
    }

    public static void endFinisher(Player player) {
        Playing old = PLAYING.get(player.getId());
        if (old != null && old.move == Moves.FINISH) {
            if (old.dash) {
                PLAYING.put(player.getId(), new Playing((byte) 0, true, old.speed, old.start, (byte) 0));
            } else {
                PLAYING.remove(player.getId());
            }
        }
    }

    public static Playing playing(Player player) {
        return PLAYING.get(player.getId());
    }

    public static boolean dashing(Player player) {
        Playing playing = PLAYING.get(player.getId());
        return playing != null && playing.dash && playing.move == 0;
    }

    public static boolean sliding(Player player) {
        Playing playing = PLAYING.get(player.getId());
        return playing != null && playing.move == Moves.SLIDE;
    }

    public static void play(AbstractClientPlayer player, byte move, float speed) {
        Playing old = PLAYING.get(player.getId());
        boolean dash = old != null && old.dash;
        byte current = old == null ? 0 : old.move;
        float now = player.tickCount;
        switch (move) {
            case Moves.DASH_START -> dash = true;
            case Moves.DASH_STOP -> dash = false;
            case Moves.END -> current = 0;
            default -> current = move;
        }
        if (move == Moves.END && old != null && old.move == 0 && !old.dash) {
            dash = false;
        }
        Playing next = new Playing(current, dash, speed, move == Moves.DASH_START || move == Moves.DASH_STOP ? (old == null ? now : old.start) : now, (byte) 0);
        if (current == 0 && !dash) {
            PLAYING.remove(player.getId());
        } else {
            PLAYING.put(player.getId(), next);
        }
    }

    public static void clear(Player player) {
        PLAYING.remove(player.getId());
    }

    @EventBusSubscriber(modid = Arsenal.MOD_ID, value = Dist.CLIENT)
    public static final class Render {
        private Render() {
        }

        @SubscribeEvent
        public static void onLeave(EntityLeaveLevelEvent event) {
            if (event.getLevel().isClientSide()) {
                PLAYING.remove(event.getEntity().getId());
            }
        }

        @SubscribeEvent
        public static void onPre(RenderPlayerEvent.Pre event) {
            Playing playing = PLAYING.get(event.getEntity().getId());
            PoseStack pose = event.getPoseStack();
            pose.pushPose();
            if (playing == null) {
                return;
            }
            Player player = event.getEntity();
            float yaw = Mth.rotLerp(event.getPartialTick(), player.yBodyRotO, player.yBodyRot) * Mth.DEG_TO_RAD;
            Vector3f axis = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
            Vector3f side = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
            float age = (player.tickCount + event.getPartialTick() - playing.start) * playing.speed;
            switch (playing.move) {
                case Moves.SLIDE -> {
                    float in = Math.min(1.0F, age / 4.0F);
                    pose.translate(0, -0.5F * in, 0);
                    pivot(pose, axis, 0.75F, 55.0F * in);
                }
                case Moves.VAULT -> {
                    float t = Math.min(1.0F, age / 11.0F);
                    float wave = Mth.sin(t * Mth.PI);
                    pivot(pose, side, 0.9F, -28.0F * wave);
                    pivot(pose, axis, 0.9F, -12.0F * wave);
                }
                case Moves.CLIMB -> {
                    float t = Math.min(1.0F, age / 16.0F);
                    pivot(pose, axis, 0.0F, -28.0F * Mth.sin(t * Mth.PI));
                }
                case Moves.HANG -> {
                }
                case Moves.FINISH -> {
                    FinisherClips.Clip clip = FinisherClips.get(playing.variant);
                    float[] body = clip.player(age);
                    float weight = Mth.clamp(Math.min(age / 3.0F, (clip.length - age) / 5.0F), 0.0F, 1.0F);
                    Vector3f forward = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
                    Vector3f right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
                    float ahead = body[FinisherClips.P_FWD] * weight;
                    float aside = body[FinisherClips.P_SIDE] * weight;
                    pose.translate(forward.x * ahead + right.x * aside, -body[FinisherClips.P_DOWN] * weight, forward.z * ahead + right.z * aside);
                    pivot(pose, new Vector3f(forward.z, 0, -forward.x), 0.0F, body[FinisherClips.P_LEAN] * weight);
                    pose.mulPose(Axis.YP.rotationDegrees(body[FinisherClips.P_YAW] * weight));
                }
                default -> {
                    if (playing.dash) {
                        pivot(pose, axis, 0.0F, -9.0F);
                    }
                }
            }
        }

        @SubscribeEvent
        public static void onPost(RenderPlayerEvent.Post event) {
            event.getPoseStack().popPose();
        }

        private static void pivot(PoseStack pose, Vector3f axis, float height, float degrees) {
            pose.translate(0, height, 0);
            pose.mulPose(Axis.of(axis).rotationDegrees(degrees));
            pose.translate(0, -height, 0);
        }
    }
}
