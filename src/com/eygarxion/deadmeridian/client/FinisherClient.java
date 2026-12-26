package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.Combat;
import com.eygarxion.deadmeridian.finisher.FinisherClips;
import com.eygarxion.deadmeridian.finisher.Finishers;
import com.eygarxion.deadmeridian.network.FinisherRequest;
import com.eygarxion.deadmeridian.network.FinisherStart;
import com.eygarxion.deadmeridian.registry.ModTags;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.CameraType;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.Input;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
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
import net.neoforged.neoforge.client.event.RenderGuiLayerEvent;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.event.RenderHighlightEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.gui.VanillaGuiLayers;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

import java.util.Optional;

import static com.eygarxion.deadmeridian.finisher.FinisherClips.*;

public final class FinisherClient {
    public static final KeyMapping KEY = new KeyMapping("key.deadmeridian.finisher", InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_G,
            "key.categories.deadmeridian");
    private static final int APPROACH = 6;
    private static int candidate = -1;
    private static int need;
    private static long readyAt;
    private static FinisherStage.Show show;
    private static CameraType saved;
    private static float punch;
    private static float punchO;
    private static float turnFrom;

    private FinisherClient() {
    }

    public static boolean active() {
        return show != null;
    }

    static FinisherStage.Show show() {
        return show;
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
                e -> e != player && e.isAlive() && e.getType().is(ModTags.ZOMBIES) && FinisherStage.ofVictim(e) == null)) {
            AABB box = entity.getBoundingBox().inflate(0.35);
            Optional<Vec3> hit = box.contains(eye) ? Optional.of(eye) : box.clip(eye, end);
            if (hit.isEmpty()) {
                continue;
            }
            double distance = eye.distanceToSqr(hit.get());
            if (distance >= best) {
                continue;
            }
            if (player.level().clip(new ClipContext(eye, hit.get(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player))
                    .getType() != HitResult.Type.MISS) {
                continue;
            }
            best = distance;
            found = entity;
        }
        return found;
    }

    private static String reason(LocalPlayer player, LivingEntity target) {
        if (ParkourClient.locked() || !Finishers.free(player)) {
            return "busy";
        }
        if (!Finishers.armed(player)) {
            return "weapon";
        }
        if (need > 0) {
            return "charge";
        }
        if (target == null || !Finishers.level(player, target)) {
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
        FinisherStage.Show started = FinisherStage.start(payload);
        Minecraft mc = Minecraft.getInstance();
        if (started == null || mc.player == null || payload.player() != mc.player.getId()) {
            return;
        }
        show = started;
        saved = mc.options.getCameraType();
        punch = punchO = 0.0F;
        turnFrom = mc.player.getYRot();
        FinisherCamera.start(started, saved.isFirstPerson());
        AccessoryClient.hiddenHead = FinisherCamera.eyes() ? mc.player.getId() : -1;
        if (!saved.isFirstPerson()) {
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
        }
    }

    private static void stop(Minecraft mc) {
        show = null;
        AccessoryClient.hiddenHead = -1;
        if (saved != null) {
            mc.options.setCameraType(saved);
            saved = null;
        }
    }

    private static float leaving() {
        float from = show.clip.kill + 4.0F;
        float part = Mth.clamp((show.performance.ticks() + 1 - from) / Math.max(1.0F, show.clip.length - 9.0F - from), 0.0F, 1.0F);
        return part * part * (3.0F - 2.0F * part);
    }

    private static void face(LocalPlayer player) {
        float part = Mth.clamp((show.performance.ticks() + 1) / (float) APPROACH, 0.0F, 1.0F);
        float yaw = Mth.rotLerp(part * part * (3.0F - 2.0F * part), turnFrom, show.yaw + show.clip.endYaw * leaving());
        player.yRotO = player.getYRot();
        player.yBodyRotO = player.yBodyRot;
        player.setYRot(yaw);
        player.setYHeadRot(yaw);
        player.yBodyRot = yaw;
        player.setXRot(player.getXRot() * 0.7F);
    }

    private static void approach(LocalPlayer player) {
        int left = Math.max(1, APPROACH - show.performance.ticks());
        Vec3 way = show.end(leaving()).subtract(player.position()).scale(1.0 / left);
        double most = Math.min(1.0, 0.7 / Math.max(0.01, way.horizontalDistance()));
        player.setDeltaMovement(way.x * most, Math.min(player.getDeltaMovement().y, 0.1), way.z * most);
    }

    private static void impacts(int tick) {
        FinisherClips.Clip clip = show.clip;
        for (int i = 0; i < clip.eventTicks.length; i++) {
            if (clip.eventTicks[i] == tick) {
                FinisherCamera.jolt(switch (clip.eventTypes[i]) {
                    case KILL, BURST -> 1.0F;
                    case HIT, STOMP, CUT, STAB -> 0.6F;
                    case THUD -> 0.35F;
                    case GRAB -> 0.2F;
                    default -> 0.0F;
                });
                if (clip.eventTypes[i] == KILL) {
                    punch = 1.0F;
                }
            }
        }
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
        public static void onTickStart(ClientTickEvent.Pre event) {
            Minecraft mc = Minecraft.getInstance();
            if (show != null && show.playing() && mc.player != null && !mc.isPaused()) {
                approach(mc.player);
            }
        }

        @SubscribeEvent
        public static void onTick(ClientTickEvent.Post event) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.level == null || mc.player == null) {
                candidate = -1;
                need = 0;
                if (show != null) {
                    stop(mc);
                }
                return;
            }
            candidate = -1;
            if (show != null) {
                while (KEY.consumeClick()) {
                }
                if (mc.isPaused()) {
                    return;
                }
                punchO = punch;
                punch *= 0.7F;
                impacts(show.performance.ticks() - 1);
                FinisherCamera.tick();
                face(mc.player);
                if (!show.playing() || !mc.player.isAlive()) {
                    stop(mc);
                }
                return;
            }
            long now = mc.level.getGameTime();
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
            if (show != null) {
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

        @SubscribeEvent(priority = EventPriority.LOWEST)
        public static void onRenderPre(RenderLivingEvent.Pre<?, ?> event) {
            if (show == null || RenderSystem.getProjectionMatrix().m33() != 0.0F) {
                return;
            }
            if (FinisherCamera.hides(event.getEntity())) {
                event.setCanceled(true);
                return;
            }
            if (!FinisherCamera.eyes() || event.getEntity() != Minecraft.getInstance().player) {
                return;
            }
            if (FinisherCamera.lowered(event.getPartialTick()) < 1.0F) {
                event.setCanceled(true);
                return;
            }
            if (event.getRenderer().getModel() instanceof HumanoidModel<?> model) {
                model.head.visible = false;
                model.hat.visible = false;
                AccessoryClient.hiddenBody = FinisherCamera.behind();
                if (AccessoryClient.hiddenBody) {
                    model.body.visible = false;
                    if (model instanceof PlayerModel<?> body) {
                        body.jacket.visible = false;
                    }
                }
            }
        }

        @SubscribeEvent
        public static void onRenderPost(RenderLivingEvent.Post<?, ?> event) {
            AccessoryClient.hiddenBody = false;
        }

        @SubscribeEvent
        public static void onCrosshair(RenderGuiLayerEvent.Pre event) {
            if (show != null && event.getName().equals(VanillaGuiLayers.CROSSHAIR)) {
                event.setCanceled(true);
            }
        }

        @SubscribeEvent
        public static void onOutline(RenderHighlightEvent.Block event) {
            if (show != null) {
                event.setCanceled(true);
            }
        }

        @SubscribeEvent
        public static void onHand(RenderHandEvent event) {
            if (show == null) {
                return;
            }
            float down = FinisherCamera.lowered(event.getPartialTick());
            if (down >= 1.0F) {
                event.setCanceled(true);
            } else if (event.getHand() == InteractionHand.MAIN_HAND) {
                event.getPoseStack().translate(0.0F, -0.9F * down * down, 0.0F);
            }
        }

        @SubscribeEvent
        public static void onFov(ViewportEvent.ComputeFov event) {
            if (show != null && punch > 0.01F) {
                event.setFOV(event.getFOV() * (1.0F - 0.07F * Mth.lerp((float) event.getPartialTick(), punchO, punch)));
            }
        }

        @SubscribeEvent
        public static void onAngles(ViewportEvent.ComputeCameraAngles event) {
            if (show != null) {
                event.setRoll(event.getRoll() + FinisherCamera.roll((float) event.getPartialTick()));
            }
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
}
