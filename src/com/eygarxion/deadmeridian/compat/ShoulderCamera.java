package com.eygarxion.deadmeridian.compat;

import com.github.exopandora.shouldersurfing.api.client.IShoulderSurfing;
import com.github.exopandora.shouldersurfing.api.client.Perspective;
import net.minecraft.client.Minecraft;


public final class ShoulderCamera {
    private ShoulderCamera() {
    }

    public static Runnable remember() {
        Perspective before = IShoulderSurfing.getInstance().isShoulderSurfing() ? Perspective.SHOULDER_SURFING
                : Minecraft.getInstance().options.getCameraType().isFirstPerson() ? Perspective.FIRST_PERSON : Perspective.SHOULDER_SURFING;
        return () -> IShoulderSurfing.getInstance().changePerspective(before);
    }

    public static void set(boolean thirdPerson) {
        IShoulderSurfing.getInstance().changePerspective(thirdPerson ? Perspective.THIRD_PERSON_BACK : Perspective.FIRST_PERSON);
    }
}
