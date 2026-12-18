package com.helcar.deadmeridian.arsenal.client;

import com.helcar.deadmeridian.arsenal.Arsenal;
import com.helcar.deadmeridian.arsenal.network.LeanInput;
import com.helcar.deadmeridian.arsenal.network.LeanSync;
import com.helcar.deadmeridian.arsenal.parkour.Lean;
import com.helcar.kiyamet.compat.Downed;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.neoforged.neoforge.client.settings.KeyConflictContext;
import net.neoforged.neoforge.client.settings.KeyModifier;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

@EventBusSubscriber(modid = Arsenal.MOD_ID, value = Dist.CLIENT)
public final class LeanClient {
    private static final float ROLL = 14.0F;
    private static final float TILT = 0.32F;
    private static final float DIP = 0.06F;
    private static final float EASE = 0.35F;
    private static final int GRACE = 6;
    private static final int TAIL = 4;
    private static final Map<Integer, Byte> SIDES = new HashMap<>();
    private static final Map<Integer, float[]> AMOUNTS = new HashMap<>();

    public static final KeyMapping LEFT = new KeyMapping("key.deadmeridian.lean_left", KeyConflictContext.IN_GAME, KeyModifier.SHIFT,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_Q, "key.categories.deadmeridian");
    public static final KeyMapping RIGHT = new KeyMapping("key.deadmeridian.lean_right", KeyConflictContext.IN_GAME, KeyModifier.SHIFT,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_E, "key.categories.deadmeridian");
    private static final KeyMapping[] KEYS = {LEFT, RIGHT};

    private static byte side;
    private static final boolean[] GUARD = new boolean[2];
    private static final int[] TAILS = new int[2];
    private static final boolean[] ARMED = new boolean[2];
    private static int modifierTick = -100;

    private LeanClient() {
    }

    public static void remote(LeanSync payload) {
        if (payload.side() == 0) {
            SIDES.remove(payload.entity());
        } else {
            SIDES.put(payload.entity(), payload.side());
        }
    }

    @SubscribeEvent
    public static void onTickStart(ClientTickEvent.Pre event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer player = mc.player;
        if (player == null) {
            return;
        }
        boolean gun = Lean.allowed(player);
        boolean[] held = new boolean[KEYS.length];
        boolean modifier = false;
        for (int i = 0; i < KEYS.length; i++) {
            held[i] = physical(mc, KEYS[i]);
            modifier |= KEYS[i].getKeyModifier().isActive(KeyConflictContext.IN_GAME);
        }
        if (modifier) {
            modifierTick = player.tickCount;
        }
        boolean recent = player.tickCount - modifierTick <= GRACE;
        for (int i = 0; i < KEYS.length; i++) {
            if (mc.screen == null && gun && (modifier || recent)) {
                GUARD[i] |= held[i];
            }
            GUARD[i] &= held[i];
            TAILS[i] = GUARD[i] ? TAIL : Math.max(0, TAILS[i] - 1);
            if (TAILS[i] > 0) {
                for (KeyMapping other : mc.options.keyMappings) {
                    if (other != KEYS[i] && !KEYS[i].isUnbound() && other.getKey().equals(KEYS[i].getKey())) {
                        swallow(other);
                    }
                }
            }
        }
        boolean[] pressed = new boolean[KEYS.length];
        for (int i = 0; i < KEYS.length; i++) {
            if (mc.screen != null) {
                ARMED[i] = false;
            } else if (!held[i]) {
                ARMED[i] = true;
            }
            pressed[i] = ARMED[i] && held[i] && KEYS[i].isConflictContextAndModifierActive();
        }
        byte want = 0;
        if (mc.screen == null && gun && !ParkourClient.locked() && !FinisherClient.active() && !Downed.is(player)) {
            want = (byte) ((pressed[1] ? 1 : 0) - (pressed[0] ? 1 : 0));
        }
        if (want != side) {
            side = want;
            PacketDistributor.sendToServer(new LeanInput(side));
        }
    }

    private static boolean physical(Minecraft mc, KeyMapping key) {
        if (key.isUnbound()) {
            return false;
        }
        InputConstants.Key bound = key.getKey();
        long window = mc.getWindow().getWindow();
        return bound.getType() == InputConstants.Type.MOUSE ? GLFW.glfwGetMouseButton(window, bound.getValue()) == GLFW.GLFW_PRESS
                : InputConstants.isKeyDown(window, bound.getValue());
    }

    private static void swallow(KeyMapping key) {
        boolean pressed = key.consumeClick();
        while (pressed) {
            pressed = key.consumeClick();
        }
    }

    @SubscribeEvent
    public static void onTickEnd(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            SIDES.clear();
            AMOUNTS.clear();
            return;
        }
        Map<Integer, Byte> targets = new HashMap<>(SIDES);
        targets.put(mc.player.getId(), side);
        for (Map.Entry<Integer, Byte> entry : targets.entrySet()) {
            AMOUNTS.computeIfAbsent(entry.getKey(), id -> new float[2]);
        }
        Iterator<Map.Entry<Integer, float[]>> it = AMOUNTS.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<Integer, float[]> entry = it.next();
            float target = targets.getOrDefault(entry.getKey(), (byte) 0);
            float[] amount = entry.getValue();
            amount[0] = amount[1];
            amount[1] += (target - amount[1]) * EASE;
            if (target == 0 && Math.abs(amount[1]) < 0.01F && Math.abs(amount[0]) < 0.01F) {
                it.remove();
            }
        }
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        side = 0;
        GUARD[0] = false;
        GUARD[1] = false;
        TAILS[0] = 0;
        TAILS[1] = 0;
        ARMED[0] = false;
        ARMED[1] = false;
        SIDES.clear();
        AMOUNTS.clear();
    }

    public static float amount(Player player, float partial) {
        float[] amount = AMOUNTS.get(player.getId());
        return amount == null ? 0.0F : Mth.lerp(partial, amount[0], amount[1]);
    }

    @SubscribeEvent
    public static void onCamera(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && !event.getCamera().isDetached()) {
            event.setRoll(event.getRoll() + amount(mc.player, (float) event.getPartialTick()) * ROLL);
        }
    }

    public static Vec3 camera(Vec3 position, float yaw, float partial) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) {
            return null;
        }
        float lean = amount(mc.player, partial);
        if (Math.abs(lean) < 0.001F) {
            return null;
        }
        return Lean.offset(mc.player, position, yaw, lean).add(0.0, -DIP * Math.abs(lean), 0.0);
    }

    public static void settle(PlayerModel<?> model) {
        model.head.x = 0.0F;
        model.head.zRot = 0.0F;
        model.body.x = 0.0F;
        model.body.zRot = 0.0F;
    }

    public static void pose(PlayerModel<?> model, Player player, float age) {
        Minecraft mc = Minecraft.getInstance();
        if (player == mc.player && !mc.gameRenderer.getMainCamera().isDetached()) {
            return;
        }
        float lean = amount(player, Mth.clamp(age - player.tickCount, 0.0F, 1.0F));
        if (Math.abs(lean) < 0.001F) {
            return;
        }
        float angle = -lean * TILT;
        float hip = model.rightLeg.y;
        float cos = Mth.cos(angle);
        float sin = Mth.sin(angle);
        for (ModelPart part : new ModelPart[]{model.head, model.hat, model.body, model.jacket, model.rightArm, model.leftArm, model.rightSleeve, model.leftSleeve}) {
            float dx = part.x;
            float dy = part.y - hip;
            part.x = cos * dx - sin * dy;
            part.y = hip + sin * dx + cos * dy;
            part.zRot += angle;
        }
    }
}
