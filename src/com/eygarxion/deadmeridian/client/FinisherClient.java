package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.Combat;
import com.eygarxion.deadmeridian.finisher.FinisherClips;
import com.eygarxion.deadmeridian.finisher.Finishers;
import com.eygarxion.deadmeridian.network.FinisherRequest;
import com.eygarxion.deadmeridian.network.FinisherStart;
import com.eygarxion.deadmeridian.entity.Snare;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.CameraType;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.player.Input;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.MovementInputUpdateEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.network.PacketDistributor;
import org.joml.Vector3f;
import org.lwjgl.glfw.GLFW;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

import static com.eygarxion.deadmeridian.finisher.FinisherClips.*;


public final class FinisherClient {
    public static final KeyMapping KEY = new KeyMapping("key.deadmeridian.finisher", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_G, "key.categories.deadmeridian");
    private static final Map<Integer, Victim> VICTIMS = new HashMap<>();
    private static final Map<Integer, Long> PERFORMERS = new HashMap<>();
    private static int candidate = -1;
    private static boolean active;
    private static int ticks;
    private static int targetId = -1;
    private static CameraType saved;
    private static long readyAt;
    private static int need;
    private static float blend;
    private static float previousBlend;
    private static float lockYaw;
    private static int length = 100;
    private static int clipIndex;
    private static boolean firstPerson;
    private static float shake;
    private static float shakeO;
    private static float punch;
    private static float punchO;

    private FinisherClient() {
    }

    public static boolean active() {
        return active;
    }

    /** How far a finisher has tipped its victim over by now: from 0, still on its own feet, to 1. */
    public static float tipped(LivingEntity entity, float partial) {
        Victim victim = VICTIMS.get(entity.getId());
        if (victim == null) {
            return 0.0F;
        }
        FinisherClips.Clip clip = FinisherClips.get(victim.clip);
        float[] frame = clip.victim(Math.min((float) (entity.level().getGameTime() - victim.start) + partial, (float) clip.length));
        return Mth.clamp((Math.max(Math.abs(frame[V_PITCH]), Math.abs(frame[V_ROLL])) - 12.0F) / 25.0F, 0.0F, 1.0F);
    }

    public static void charge(int value) {
        need = Math.max(0, value);
    }

    private static LivingEntity pick(LocalPlayer player) {
        double reach = player.entityInteractionRange();
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getViewVector(1.0F);
        Vec3 end = eye.add(look.scale(reach));
        AABB area = player.getBoundingBox().expandTowards(look.scale(reach)).inflate(1.0);
        LivingEntity found = null;
        double best = Double.MAX_VALUE;
        for (LivingEntity entity : player.level().getEntitiesOfClass(LivingEntity.class, area,
                e -> e != player && e.isAlive() && e.getType().is(ModTags.ZOMBIES) && !VICTIMS.containsKey(e.getId()))) {
            AABB box = entity.getBoundingBox().inflate(0.35);
            Optional<Vec3> hit = box.contains(eye) ? Optional.of(eye) : box.clip(eye, end);
            if (hit.isEmpty()) {
                continue;
            }
            double distance = eye.distanceToSqr(hit.get());
            if (distance >= best) {
                continue;
            }
            if (player.level().clip(new ClipContext(eye, hit.get(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() != HitResult.Type.MISS) {
                continue;
            }
            best = distance;
            found = entity;
        }
        return found;
    }

    private static String reason(LocalPlayer player, LivingEntity target) {
        if (ParkourClient.locked()) {
            return "busy";
        }
        if (!Finishers.armed(player)) {
            return "weapon";
        }
        if (need > 0) {
            return "charge";
        }
        if (target == null) {
            return "target";
        }
        if (Finishers.boss(target)) {
            return "boss";
        }
        if (!Finishers.lethal(player, target)) {
            return "health";
        }
        return null;
    }

    public static void start(FinisherStart payload) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        long now = mc.level.getGameTime();
        Entity performer = mc.level.getEntity(payload.player());
        if (performer instanceof Player player) {
            ParkourAnimations.finisher(player, payload.clip());
            PERFORMERS.put(player.getId(), now + FinisherClips.get(payload.clip()).length);
        }
        Entity victim = mc.level.getEntity(payload.target());
        float dirX = 0.0F;
        float dirZ = 1.0F;
        if (performer != null && victim != null) {
            double dx = victim.getX() - performer.getX();
            double dz = victim.getZ() - performer.getZ();
            double distance = Math.sqrt(dx * dx + dz * dz);
            if (distance > 0.01) {
                dirX = (float) (dx / distance);
                dirZ = (float) (dz / distance);
            } else {
                float yaw = performer.getYRot() * Mth.DEG_TO_RAD;
                dirX = -Mth.sin(yaw);
                dirZ = Mth.cos(yaw);
            }
        }
        VICTIMS.put(payload.target(), new Victim(payload.clip(), now, payload.player(), dirX, dirZ));
        if (performer == mc.player) {
            active = true;
            ticks = 0;
            length = FinisherClips.get(payload.clip()).length;
            clipIndex = payload.clip();
            targetId = payload.target();
            saved = mc.options.getCameraType();
            firstPerson = saved.isFirstPerson();
            AccessoryClient.hiddenHead = firstPerson ? mc.player.getId() : -1;
            shake = shakeO = punch = punchO = 0.0F;
            if (!firstPerson) {
                mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            }
            Entity target = mc.level.getEntity(payload.target());
            if (target != null) {
                Vec3 dir = target.position().subtract(mc.player.position());
                lockYaw = (float) (Mth.atan2(dir.z, dir.x) * Mth.RAD_TO_DEG) - 90.0F;
            } else {
                lockYaw = mc.player.getYRot();
            }
            face(mc.player);
        }
    }

    private static void face(Player player) {
        player.setYRot(lockYaw);
        player.yRotO = lockYaw;
        player.setYHeadRot(lockYaw);
        player.yBodyRot = lockYaw;
        player.yBodyRotO = lockYaw;
        player.setXRot(0);
    }

    private static void impacts(FinisherClips.Clip clip, int tick) {
        for (int i = 0; i < clip.eventTicks.length; i++) {
            if (clip.eventTicks[i] != tick) {
                continue;
            }
            float strength = switch (clip.eventTypes[i]) {
                case KILL -> 1.0F;
                case HIT, STOMP, CUT, STAB -> 0.6F;
                case THUD -> 0.4F;
                default -> 0.0F;
            };
            shake = Math.max(shake, strength);
            if (clip.eventTypes[i] == KILL) {
                punch = 1.0F;
            }
        }
    }

    public static float fov(float partial) {
        if (!active || !firstPerson) {
            return 1.0F;
        }
        return 1.0F - 0.07F * Mth.lerp(partial, punchO, punch);
    }

    private static float[] shakeAngles(float partial) {
        float amount = Mth.lerp(partial, shakeO, shake);
        if (amount <= 0.01F) {
            return new float[]{0.0F, 0.0F};
        }
        float t = ticks + partial;
        float scale = firstPerson ? 3.2F : 1.4F;
        return new float[]{Mth.sin(t * 2.9F) * amount * scale * 0.6F, Mth.cos(t * 3.7F) * amount * scale};
    }

    private static float[] firstPersonView(Minecraft mc, Vec3 current, float yRot, float xRot, float partial, float amount) {
        FinisherClips.Clip clip = FinisherClips.get(clipIndex);
        float t = Math.min(ticks + partial, (float) clip.length);
        float[] pose = clip.player(t);
        float weight = Mth.clamp(Math.min(t / 3.0F, (clip.length - t) / 5.0F), 0.0F, 1.0F);
        float yaw = lockYaw * Mth.DEG_TO_RAD;
        Vec3 forward = new Vec3(-Mth.sin(yaw), 0.0, Mth.cos(yaw));
        Vec3 right = new Vec3(-Mth.cos(yaw), 0.0, -Mth.sin(yaw));
        Vec3 up = new Vec3(0.0, 1.0, 0.0);
        float headPitch = pose[P_HP] * Mth.DEG_TO_RAD;
        float headYaw = pose[P_HY] * Mth.DEG_TO_RAD;
        double eyeUp = 0.12 * Mth.cos(headPitch) - 0.06 * Mth.sin(headPitch);
        double eyeForward = 0.12 * Mth.sin(headPitch) + 0.06 * Mth.cos(headPitch);
        double eyeSide = eyeForward * Mth.sin(headYaw);
        eyeForward *= Mth.cos(headYaw);
        float bodyYaw = pose[P_YAW] * weight * Mth.DEG_TO_RAD;
        Vec3 turnedForward = forward.scale(Mth.cos(bodyYaw)).subtract(right.scale(Mth.sin(bodyYaw)));
        Vec3 turnedRight = right.scale(Mth.cos(bodyYaw)).add(forward.scale(Mth.sin(bodyYaw)));
        Vec3 eye = turnedRight.scale(eyeSide).add(up.scale(1.5 + eyeUp)).add(turnedForward.scale(eyeForward));
        Vec3 axis = new Vec3(forward.z, 0.0, -forward.x);
        double lean = pose[P_LEAN] * weight * Mth.DEG_TO_RAD;
        eye = eye.scale(Math.cos(lean)).add(axis.cross(eye).scale(Math.sin(lean))).add(axis.scale(axis.dot(eye) * (1.0 - Math.cos(lean))));
        Vec3 body = forward.scale(pose[P_FWD] * weight).add(right.scale(pose[P_SIDE] * weight)).add(0.0, -pose[P_DOWN] * weight, 0.0);
        Vec3 camera = mc.player.getPosition(partial).add(body).add(eye);
        float[] jitter = shakeAngles(partial);
        float viewYaw = lockYaw - pose[P_YAW] * weight + pose[P_HY] * weight;
        float viewPitch = (pose[P_HP] + pose[P_LEAN] * 0.8F) * weight;
        Entity target = mc.level.getEntity(targetId);
        if (target != null) {
            float[] victim = clip.victim(t);
            float pitch = victim[V_PITCH] * Mth.DEG_TO_RAD;
            float roll = victim[V_ROLL] * Mth.DEG_TO_RAD;
            double height = 0.95 * victim[V_SQUASH];
            Vec3 head = target.getPosition(partial).add(0.0, height * Mth.cos(pitch) * Mth.cos(roll), 0.0)
                    .add(forward.scale(height * Mth.sin(pitch))).add(right.scale(height * Mth.sin(roll) * Mth.cos(pitch)));
            Vec3 look = head.subtract(camera);
            float lookYaw = (float) (Mth.atan2(look.z, look.x) * Mth.RAD_TO_DEG) - 90.0F;
            float lookPitch = (float) (-(Mth.atan2(look.y, Math.sqrt(look.x * look.x + look.z * look.z)) * Mth.RAD_TO_DEG));
            float afterKill = Mth.clamp((t - clip.kill + 2.0F) / 8.0F, 0.0F, 1.0F);
            float turning = Math.abs(clip.player(t + 1.0F)[P_YAW] - clip.player(Math.max(0.0F, t - 1.0F))[P_YAW]) * 0.5F;
            float steady = Mth.clamp(1.0F - (turning - 6.0F) / 10.0F, 0.0F, 1.0F);
            float follow = Mth.lerp(afterKill, 0.45F, 0.8F) * steady * weight;
            viewYaw = Mth.rotLerp(follow, viewYaw, lookYaw);
            viewPitch = Mth.lerp(follow, viewPitch, lookPitch);
        }
        viewYaw += jitter[1];
        viewPitch += jitter[0];
        float e = amount * amount * (3.0F - 2.0F * amount);
        Vec3 pos = current.lerp(camera, e);
        return new float[]{(float) pos.x, (float) pos.y, (float) pos.z, Mth.rotLerp(e, yRot, viewYaw), Mth.lerp(e, xRot, viewPitch)};
    }

    public static float[] camera(Vec3 current, float yRot, float xRot, float partial) {
        Minecraft mc = Minecraft.getInstance();
        float amount = Mth.lerp(partial, previousBlend, blend);
        if (!active && amount <= 0.0F || mc.player == null || mc.level == null) {
            return null;
        }
        if (firstPerson) {
            return firstPersonView(mc, current, yRot, xRot, partial, amount);
        }
        Entity target = mc.level.getEntity(targetId);
        Vec3 me = mc.player.getPosition(partial);
        Vec3 other = target != null ? target.getPosition(partial) : me.add(mc.player.getLookAngle().multiply(1.0, 0.0, 1.0));
        Vec3 dir = other.subtract(me).multiply(1.0, 0.0, 1.0);
        dir = dir.lengthSqr() < 1.0E-4 ? new Vec3(0.0, 0.0, 1.0) : dir.normalize();
        float orbit = (ticks + partial) * 0.55F * Mth.DEG_TO_RAD;
        Vec3 side = new Vec3(-dir.z, 0.0, dir.x);
        Vec3 swing = side.scale(Mth.cos(orbit)).add(dir.scale(-Mth.sin(orbit)));
        Vec3 focus = me.add(other).scale(0.5).add(0.0, 1.05, 0.0);
        Vec3 eye = focus.add(swing.scale(2.9)).add(dir.scale(-0.7)).add(0.0, 0.45, 0.0);
        Vec3 look = focus.subtract(eye);
        float yaw = (float) (Mth.atan2(look.z, look.x) * Mth.RAD_TO_DEG) - 90.0F;
        float pitch = (float) (-(Mth.atan2(look.y, Math.sqrt(look.x * look.x + look.z * look.z)) * Mth.RAD_TO_DEG));
        float e = amount * amount * (3.0F - 2.0F * amount);
        Vec3 pos = current.lerp(eye, e);
        if (mc.level.clip(new ClipContext(focus, pos, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, mc.player)).getType() != HitResult.Type.MISS) {
            Vec3 alt = focus.add(swing.scale(-2.9)).add(dir.scale(-0.7)).add(0.0, 0.45, 0.0);
            pos = current.lerp(alt, e);
            look = focus.subtract(alt);
            yaw = (float) (Mth.atan2(look.z, look.x) * Mth.RAD_TO_DEG) - 90.0F;
        }
        float[] jitter = shakeAngles(partial);
        return new float[]{(float) pos.x, (float) pos.y, (float) pos.z, Mth.rotLerp(e, yRot, yaw) + jitter[1], Mth.lerp(e, xRot, pitch) + jitter[0]};
    }

    private static void prompt(GuiGraphics graphics, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (candidate < 0 || mc.options.hideGui) {
            return;
        }
        MutableComponent text = Component.translatable("gui.deadmeridian.finisher", KEY.getTranslatedKeyMessage());
        int w = mc.font.width(text);
        int x = graphics.guiWidth() / 2 - w / 2;
        int y = graphics.guiHeight() / 2 - 22;
        graphics.fill(x - 4, y - 3, x + w + 4, y + 10, 0xA0101010);
        graphics.renderOutline(x - 4, y - 3, w + 8, 13, 0xFFB8352A);
        graphics.drawString(mc.font, text, x, y, 0xFFE8E0C8, false);
    }

    @EventBusSubscriber(modid = Combat.MOD_ID, value = Dist.CLIENT)
    public static final class Events {
        private Events() {
        }

        @SubscribeEvent
        public static void onTick(ClientTickEvent.Post event) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null || mc.player == null) {
                candidate = -1;
                need = 0;
                active = false;
                VICTIMS.clear();
                PERFORMERS.clear();
                return;
            }
            long now = mc.level.getGameTime();
            PERFORMERS.entrySet().removeIf(entry -> {
                if (now < entry.getValue()) {
                    return false;
                }
                Entity performer = mc.level.getEntity(entry.getKey());
                if (performer instanceof Player player) {
                    ParkourAnimations.endFinisher(player);
                }
                return true;
            });
            VICTIMS.entrySet().removeIf(entry -> now - entry.getValue().start > FinisherClips.get(entry.getValue().clip).length + 40);
            previousBlend = blend;
            shakeO = shake;
            punchO = punch;
            shake *= 0.72F;
            punch *= 0.7F;
            if (active) {
                ticks++;
                impacts(FinisherClips.get(clipIndex), ticks);
                face(mc.player);
                blend = ticks < 8 ? ticks / 8.0F : ticks > length - 10 ? Math.max(0, length - ticks) / 10.0F : 1.0F;
                if (ticks >= length || !mc.player.isAlive()) {
                    active = false;
                    blend = 0.0F;
                    previousBlend = 0.0F;
                    AccessoryClient.hiddenHead = -1;
                    if (saved != null) {
                        mc.options.setCameraType(saved);
                        saved = null;
                    }
                }
                while (KEY.consumeClick()) {
                }
                candidate = -1;
                return;
            }
            candidate = -1;
            LivingEntity target = mc.screen == null ? pick(mc.player) : null;
            String why = reason(mc.player, target);
            if (why == null && now >= readyAt) {
                candidate = target.getId();
            }
            while (KEY.consumeClick()) {
                if (candidate >= 0) {
                    PacketDistributor.sendToServer(new FinisherRequest(candidate));
                    readyAt = now + 10;
                } else if (why != null) {
                    MutableComponent message = "charge".equals(why) ? Component.translatable("gui.deadmeridian.finisher.charge", need)
                            : Component.translatable("gui.deadmeridian.finisher." + why);
                    mc.player.displayClientMessage(message, true);
                }
            }
        }

        @SubscribeEvent
        public static void onInput(MovementInputUpdateEvent event) {
            if (active) {
                Input input = event.getInput();
                input.forwardImpulse = 0.0F;
                input.leftImpulse = 0.0F;
                input.jumping = false;
                input.shiftKeyDown = false;
                input.up = false;
                input.down = false;
                input.left = false;
                input.right = false;
            }
        }

        /** Last of all, because the pose pushed here only comes off again if nobody stops the drawing. */
        @SubscribeEvent(priority = EventPriority.LOWEST)
        public static void onRenderPre(RenderLivingEvent.Pre<?, ?> event) {
            LivingEntity entity = event.getEntity();
            Victim victim = entity instanceof Player ? null : VICTIMS.get(entity.getId());
            PoseStack pose = event.getPoseStack();
            pose.pushPose();
            if (entity == Minecraft.getInstance().player && active && firstPerson && event.getRenderer().getModel() instanceof HumanoidModel<?> model) {
                model.head.visible = false;
                model.hat.visible = false;
            }
            if (victim == null) {
                return;
            }
            float t = (float) (entity.level().getGameTime() - victim.start) + event.getPartialTick();
            FinisherClips.Clip clip = FinisherClips.get(victim.clip);
            float[] frame = clip.victim(Math.min(t, (float) clip.length));
            entity.deathTime = 0;
            entity.hurtTime = Math.min(entity.hurtTime, 0);
            Vector3f forward = new Vector3f(victim.dirX, 0.0F, victim.dirZ);
            if (entity instanceof Snare snare) {
                tongue(snare, clip.name, t, victim, event.getPartialTick());
            }
            Vector3f side = new Vector3f(-forward.z, 0.0F, forward.x);
            Vector3f up = new Vector3f(0.0F, 1.0F, 0.0F);
            pose.mulPose(Axis.of(new Vector3f(up).cross(forward)).rotationDegrees(frame[V_PITCH]));
            pose.mulPose(Axis.of(new Vector3f(up).cross(side)).rotationDegrees(frame[V_ROLL]));
            pose.mulPose(Axis.YP.rotationDegrees(frame[V_YAW]));
            float squash = frame[V_SQUASH];
            if (squash != 1.0F) {
                pose.scale(1.0F + (1.0F - squash) * 0.4F, squash, 1.0F + (1.0F - squash) * 0.4F);
            }
        }

        private static void tongue(Snare snare, String clip, float t, Victim victim, float partial) {
            Entity attacker = snare.level().getEntity(victim.attacker);
            snare.cinematicReach = 0.0F;
            if (attacker == null) {
                return;
            }
            Vec3 at = attacker.getPosition(partial);
            Vec3 forward = new Vec3(victim.dirX, 0.0, victim.dirZ);
            Vec3 side = new Vec3(victim.dirZ, 0.0, -victim.dirX);
            if (clip.equals("snare_tongue")) {
                float reach = t < 5.0F ? 0.0F : t < 9.0F ? (t - 5.0F) / 4.0F : t < 27.0F ? 1.0F : Math.max(0.0F, 1.0F - (t - 27.0F) / 3.0F);
                Vec3 hand = at.add(0.0, 1.2, 0.0).add(forward.scale(0.45)).add(side.scale(0.3));
                snare.cinematicTongue = t < 27.0F ? hand : hand.add(forward.scale(0.4)).add(0.0, -0.5, 0.0);
                snare.cinematicReach = reach;
            } else if (clip.equals("snare_under")) {
                float reach = t < 3.0F ? 0.0F : t < 9.0F ? (t - 3.0F) / 6.0F : t < 13.0F ? 1.0F : Math.max(0.0F, 1.0F - (t - 13.0F) / 5.0F);
                snare.cinematicTongue = at.add(0.0, 1.55, 0.0).subtract(forward.scale(1.6));
                snare.cinematicReach = reach;
            }
        }

        @SubscribeEvent
        public static void onFov(ViewportEvent.ComputeFov event) {
            float scale = fov((float) event.getPartialTick());
            if (scale != 1.0F) {
                event.setFOV(event.getFOV() * scale);
            }
        }

        @SubscribeEvent
        public static void onRenderPost(RenderLivingEvent.Post<?, ?> event) {
            event.getPoseStack().popPose();
        }
    }

    @EventBusSubscriber(modid = Combat.MOD_ID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class Setup {
        private Setup() {
        }

        @SubscribeEvent
        public static void onKeys(RegisterKeyMappingsEvent event) {
            event.register(KEY);
            event.register(LeanClient.LEFT);
            event.register(LeanClient.RIGHT);
        }

        @SubscribeEvent
        public static void onLayers(RegisterGuiLayersEvent event) {
            event.registerAbove(VanillaGuiLayers.CROSSHAIR, ResourceLocation.fromNamespaceAndPath(Combat.MOD_ID, "finisher"), FinisherClient::prompt);
        }
    }

    private record Victim(byte clip, long start, int attacker, float dirX, float dirZ) {
    }
}
