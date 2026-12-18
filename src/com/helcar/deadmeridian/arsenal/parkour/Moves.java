package com.helcar.deadmeridian.arsenal.parkour;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;


public final class Moves {
    public static final byte DASH_START = 1;
    public static final byte DASH_STOP = 2;
    public static final byte VAULT = 3;
    public static final byte HANG = 4;
    public static final byte CLIMB = 5;
    public static final byte SLIDE = 6;
    public static final byte END = 7;
    public static final byte FINISH = 8;

    public static final ResourceLocation DASH_SPEED = ResourceLocation.fromNamespaceAndPath("deadmeridian", "dash");
    private static final ResourceLocation SPRINT = ResourceLocation.withDefaultNamespace("sprinting");
    public static final double DASH_BONUS = 0.25;

    private Moves() {
    }

    public static boolean locks(byte move) {
        return move == VAULT || move == HANG || move == CLIMB || move == FINISH;
    }

    public static double ratio(Player player) {
        AttributeInstance speed = player.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return 1.0;
        }
        double value = speed.getValue();
        if (speed.getModifier(SPRINT) != null) {
            value /= 1.3;
        }
        if (speed.getModifier(DASH_SPEED) != null) {
            value /= 1.0 + DASH_BONUS;
        }
        return Math.max(0.5, Math.min(1.3, value / 0.1));
    }
}
