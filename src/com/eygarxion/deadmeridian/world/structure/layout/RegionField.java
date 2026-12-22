package com.eygarxion.deadmeridian.world.structure.layout;



public final class RegionField {
    private final long seed;
    private final int scale;

    public RegionField(long seed, int scale) {
        this.seed = seed * 6364136223846793005L + 1442695040888963407L;
        this.scale = Math.max(64, scale);
    }

    public double value(int x, int z) {
        double a = octave(x / (double) scale, z / (double) scale, seed);
        double b = octave(x / (scale * 0.37), z / (scale * 0.37), seed ^ 0x5DEECE66DL);
        return clamp(0.72 * a + 0.28 * b);
    }

    public static Region region(double value) {
        if (value < 0.3) {
            return Region.WILDERNESS;
        }
        if (value < 0.5) {
            return Region.RURAL;
        }
        return value < 0.72 ? Region.NORMAL : Region.DENSE;
    }

    public static double multiplier(double value, double[] anchors) {
        double[] at = {0.15, 0.4, 0.61, 0.85};
        if (value <= at[0]) {
            return anchors[0];
        }
        for (int i = 1; i < at.length; i++) {
            if (value <= at[i]) {
                double t = (value - at[i - 1]) / (at[i] - at[i - 1]);
                t = t * t * (3 - 2 * t);
                return anchors[i - 1] + (anchors[i] - anchors[i - 1]) * t;
            }
        }
        return anchors[3];
    }

    private static double octave(double x, double z, long salt) {
        int x0 = (int) Math.floor(x);
        int z0 = (int) Math.floor(z);
        double fx = smooth(x - x0);
        double fz = smooth(z - z0);
        double top = lerp(corner(x0, z0, salt), corner(x0 + 1, z0, salt), fx);
        double bottom = lerp(corner(x0, z0 + 1, salt), corner(x0 + 1, z0 + 1, salt), fx);
        return lerp(top, bottom, fz);
    }

    private static double corner(int x, int z, long salt) {
        long h = salt ^ (x * 0x9E3779B97F4A7C15L) ^ (z * 0xC2B2AE3D27D4EB4FL);
        h = (h ^ (h >>> 31)) * 0xBF58476D1CE4E5B9L;
        h = (h ^ (h >>> 29)) * 0x94D049BB133111EBL;
        h ^= h >>> 32;
        return (h >>> 11) * 0x1.0p-53;
    }

    private static double smooth(double t) {
        return t * t * t * (t * (t * 6 - 15) + 10);
    }

    private static double lerp(double a, double b, double t) {
        return a + (b - a) * t;
    }

    private static double clamp(double v) {
        return Math.max(0, Math.min(1, (v - 0.5) * 1.6 + 0.5));
    }
}
