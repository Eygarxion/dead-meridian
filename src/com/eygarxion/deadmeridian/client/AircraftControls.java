package com.eygarxion.deadmeridian.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;


public final class AircraftControls {
    private AircraftControls() {
    }

    public static float[] read() {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null || minecraft.screen != null) {
            return new float[3];
        }
        float lift = (minecraft.options.keyJump.isDown() ? 1.0F : 0.0F) - (minecraft.options.keySprint.isDown() ? 1.0F : 0.0F);
        return new float[]{player.input.forwardImpulse, player.input.leftImpulse, lift};
    }
}
