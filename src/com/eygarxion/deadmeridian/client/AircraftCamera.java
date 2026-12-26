package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.compat.ShoulderCamera;
import com.eygarxion.deadmeridian.entity.Aircraft;
import com.eygarxion.deadmeridian.entity.Motorcycle;
import com.eygarxion.deadmeridian.entity.Wheelchair;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.CalculateDetachedCameraDistanceEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;

@EventBusSubscriber(modid = DeadMeridian.MOD_ID, value = Dist.CLIENT)
public final class AircraftCamera {
    private static boolean aboard;
    private static boolean chase;
    private static Runnable restore;

    private AircraftCamera() {
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Pre event) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        boolean riding = player != null && (player.getVehicle() instanceof Aircraft || player.getVehicle() instanceof Wheelchair
                || player.getVehicle() instanceof Motorcycle);
        if (riding && !aboard) {
            aboard = true;
            chase = player.getVehicle() instanceof Motorcycle;
            restore = remember(minecraft);
            apply(minecraft);
        } else if (!riding && aboard) {
            aboard = false;
            if (restore != null) {
                restore.run();
                restore = null;
            }
            return;
        }
        if (!riding) {
            return;
        }
        boolean toggled = false;
        while (minecraft.options.keyTogglePerspective.consumeClick()) {
            toggled = true;
        }
        if (toggled) {
            chase = !chase;
            apply(minecraft);
        }
    }

    @SubscribeEvent
    public static void onDistance(CalculateDetachedCameraDistanceEvent event) {
        if (aboard && chase && Minecraft.getInstance().player != null && Minecraft.getInstance().player.getVehicle() instanceof Aircraft aircraft) {
            event.setDistance(aircraft.kind == Aircraft.Kind.HUEY ? 15.0F : 10.0F);
        } else if (aboard && chase && Minecraft.getInstance().player != null && Minecraft.getInstance().player.getVehicle() instanceof Motorcycle) {
            event.setDistance(6.0F);
        }
    }

    private static Runnable remember(Minecraft minecraft) {
        if (shoulder()) {
            return ShoulderCamera.remember();
        }
        CameraType type = minecraft.options.getCameraType();
        return () -> minecraft.options.setCameraType(type);
    }

    private static void apply(Minecraft minecraft) {
        if (shoulder()) {
            ShoulderCamera.set(chase);
        }
        CameraType type = chase ? CameraType.THIRD_PERSON_BACK : CameraType.FIRST_PERSON;
        if (minecraft.options.getCameraType() != type) {
            minecraft.options.setCameraType(type);
        }
    }

    private static boolean shoulder() {
        return ModList.get().isLoaded("shouldersurfing");
    }
}
