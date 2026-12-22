package com.eygarxion.deadmeridian.world.raid;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.function.DoubleSupplier;


public final class RaidRules {
    public enum Kind { SMALL, BIG, BOSS }

    public record Tier(int from, double small, double big, double boss, int smallMin, int smallMax, int bigMin, int bigMax,
                       double specials, double health, double damage) {
        public double weight(Kind kind) {
            return switch (kind) {
                case SMALL -> small;
                case BIG -> big;
                case BOSS -> boss;
            };
        }

        public double share(Kind kind) {
            double total = small + big + boss;
            return total <= 0.0 ? (kind == Kind.SMALL ? 1.0 : 0.0) : weight(kind) / total;
        }
    }

    public record Plan(int night, Kind kind, int total, Tier tier, double scale) {
    }

    private RaidRules() {
    }

    public static Tier tier(List<Tier> tiers, int night) {
        Tier found = null;
        for (Tier tier : tiers) {
            if (night >= tier.from()) {
                found = tier;
            }
        }
        return found;
    }

    public static int bossEvery(int day) {
        return day < 21 ? 5 : day < 51 ? 4 : day < 101 ? 3 : 2;
    }

    public static double pressure(int day) {
        return Math.max(0.0, Math.min(1.0, (day - 3) / 97.0));
    }

    public static Plan plan(Tier tier, int night, Kind kind, int players, List<Double> scales, DoubleSupplier random) {
        double scale = scale(scales, players);
        int base = kind == Kind.BIG ? between(tier.bigMin(), tier.bigMax(), random) : between(tier.smallMin(), tier.smallMax(), random);
        return new Plan(night, kind, Math.max(1, (int) Math.round(base * scale)), tier, scale);
    }

    public static Kind pick(Tier tier, double roll) {
        double small = tier.share(Kind.SMALL);
        double big = tier.share(Kind.BIG);
        if (roll < small) {
            return Kind.SMALL;
        }
        return roll < small + big ? Kind.BIG : Kind.BOSS;
    }

    public static double scale(List<Double> scales, int players) {
        if (scales.isEmpty() || players <= 0) {
            return 1.0;
        }
        return scales.get(Math.min(players, scales.size()) - 1);
    }

    private static int between(int min, int max, DoubleSupplier random) {
        int low = Math.min(min, max);
        int high = Math.max(min, max);
        return low + (int) Math.floor(random.getAsDouble() * (high - low + 1));
    }

    public static List<List<Integer>> groups(double[] xs, double[] zs, double distance) {
        int n = xs.length;
        int[] parent = new int[n];
        for (int i = 0; i < n; i++) {
            parent[i] = i;
        }
        double limit = distance * distance;
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                double dx = xs[i] - xs[j];
                double dz = zs[i] - zs[j];
                if (dx * dx + dz * dz <= limit) {
                    parent[find(parent, i)] = find(parent, j);
                }
            }
        }
        List<List<Integer>> result = new ArrayList<>();
        int[] slot = new int[n];
        Arrays.fill(slot, -1);
        for (int i = 0; i < n; i++) {
            int root = find(parent, i);
            if (slot[root] < 0) {
                slot[root] = result.size();
                result.add(new ArrayList<>());
            }
            result.get(slot[root]).add(i);
        }
        return result;
    }

    private static int find(int[] parent, int i) {
        while (parent[i] != i) {
            parent[i] = parent[parent[i]];
            i = parent[i];
        }
        return i;
    }
}
