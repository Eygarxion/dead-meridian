package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.network.RaidSignal;
import com.eygarxion.deadmeridian.registry.ModSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;


@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class RaidClient {
    private static final int SHAKE = 150;
    private static final int MUSIC_DELAY = 110;

    private static boolean active;
    private static int shake;
    private static int musicIn;

    private RaidClient() {
    }

    public static void accept(RaidSignal signal) {
        Minecraft minecraft = Minecraft.getInstance();
        if (signal.phase() == RaidSignal.START) {
            active = true;
            shake = SHAKE;
            musicIn = MUSIC_DELAY;
            minecraft.getMusicManager().stopPlaying();
            minecraft.getSoundManager().play(SimpleSoundInstance.forUI(ModSounds.RAID_HORDE.get(), 1.0F, 1.0F));
        } else {
            active = false;
            shake = 0;
            musicIn = 0;
            minecraft.getMusicManager().stopPlaying();
        }
    }

    public static boolean active() {
        return active && musicIn == 0;
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        if (shake > 0) {
            shake--;
        }
        if (musicIn > 0 && --musicIn == 0) {
            Minecraft.getInstance().getMusicManager().stopPlaying();
        }
    }

    @SubscribeEvent
    public static void onCamera(ViewportEvent.ComputeCameraAngles event) {
        if (shake <= 0) {
            return;
        }
        float t = (shake - (float) event.getPartialTick()) / SHAKE;
        float strength = Mth.sin(t * Mth.PI) * 1.6F;
        float time = (Minecraft.getInstance().player != null ? Minecraft.getInstance().player.tickCount : 0) + (float) event.getPartialTick();
        event.setPitch(event.getPitch() + Mth.sin(time * 2.7F) * strength * 0.6F);
        event.setYaw(event.getYaw() + Mth.sin(time * 2.1F + 1.3F) * strength * 0.4F);
        event.setRoll(event.getRoll() + Mth.sin(time * 3.3F + 0.7F) * strength);
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        active = false;
        shake = 0;
        musicIn = 0;
    }
}
