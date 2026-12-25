package com.eygarxion.deadmeridian.client.rig;

/** Shapes for the way between two values, all from 0 to 1. */
public final class Ease {
    private static final String[] NAMES = {"", "in", "out", "both", "line", "snap", "back"};

    private Ease() {
    }

    static int byName(String name) {
        for (int i = 1; i < NAMES.length; i++) {
            if (NAMES[i].equals(name)) {
                return i;
            }
        }
        throw new IllegalArgumentException("unknown ease: " + name);
    }

    static float of(int kind, float u) {
        float left = 1.0F - u;
        return switch (kind) {
            case 1 -> u * u;
            case 2 -> 1.0F - left * left;
            case 3 -> smooth(u);
            case 5 -> 1.0F - left * left * left * left;
            case 6 -> 1.0F + 2.7F * -left * left * left + 1.7F * left * left;
            default -> u;
        };
    }

    public static float smooth(float u) {
        return u * u * (3.0F - 2.0F * u);
    }

    /** 0 before the first time, 1 after the second, smooth between them. */
    public static float ramp(float value, float from, float to) {
        if (value <= from) {
            return 0.0F;
        }
        return value >= to ? 1.0F : smooth((value - from) / (to - from));
    }

    /** Up between the first two times, down again between the last two. */
    public static float window(float value, float from, float full, float fade, float to) {
        return ramp(value, from, full) * (1.0F - ramp(value, fade, to));
    }

    public static float clamp(float value, float min, float max) {
        return value < min ? min : Math.min(value, max);
    }

    public static float lerp(float t, float a, float b) {
        return a + (b - a) * t;
    }
}
