package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.feel.FeelConfig;
import com.eygarxion.deadmeridian.network.TowerTremor;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class TowerClient {
    private static final float SWAY = 0.14F;
    private static final float LEAN = 3.4F;

    private static float strength;
    private static int length;
    private static int age;

    private TowerClient() {
    }

    public static void accept(TowerTremor tremor) {
        strength = tremor.strength();
        length = tremor.ticks();
        age = 0;
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        if (length > 0 && !Minecraft.getInstance().isPaused() && ++age >= length) {
            length = 0;
        }
    }

    @SubscribeEvent
    public static void onCamera(ViewportEvent.ComputeCameraAngles event) {
        if (length <= 0 || !FeelConfig.on(FeelConfig.CAMERA)) {
            return;
        }
        float time = age + (float) event.getPartialTick();
        float in = Mth.clamp(time / 18.0F, 0.0F, 1.0F);
        float out = Mth.clamp((length - time) / (length * 0.6F), 0.0F, 1.0F);
        float amount = in * in * out * strength * FeelConfig.intensity();
        float sway = Mth.sin(time * SWAY);
        float rattle = Mth.sin(time * 2.3F) * 0.6F + Mth.sin(time * 3.7F + 1.1F) * 0.4F;
        event.setRoll(event.getRoll() + (sway * LEAN + rattle * 0.35F) * amount);
        event.setPitch(event.getPitch() + (Mth.sin(time * SWAY * 1.7F + 0.8F) * 0.9F + Mth.sin(time * 2.9F) * 0.3F) * amount);
        event.setYaw(event.getYaw() + Mth.sin(time * SWAY * 0.9F + 1.9F) * 0.7F * amount);
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        length = 0;
    }
}
