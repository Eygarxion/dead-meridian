package com.eygarxion.deadmeridian.world.structure.layout;

import java.util.List;
import java.util.Random;

public record Layer(String id, int spacing, int separation, int salt, List<Entry> entries) {
    public record Entry(String id, int weight, Profile profile, Object handle) {
    }

    public int cellOf(int chunk) {
        return Math.floorDiv(chunk, spacing);
    }

    public int[] candidateChunk(long seed, int cellX, int cellZ) {
        return candidateChunk(seed, spacing, separation, salt, cellX, cellZ);
    }

    public static int[] candidateChunk(long seed, int spacing, int separation, int salt, int cellX, int cellZ) {
        Random random = new Random(seed + cellX * 341873128712L + cellZ * 132897987541L + salt);
        int range = spacing - separation;
        return new int[]{cellX * spacing + random.nextInt(range), cellZ * spacing + random.nextInt(range)};
    }

    public int reach() {
        int max = 0;
        for (Entry entry : entries) {
            max = Math.max(max, entry.profile().extent());
        }
        return max;
    }

    public int priority() {
        int max = 0;
        for (Entry entry : entries) {
            max = Math.max(max, entry.profile().category().priority);
        }
        return max;
    }
}
