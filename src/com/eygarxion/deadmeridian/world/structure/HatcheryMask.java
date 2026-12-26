package com.eygarxion.deadmeridian.world.structure;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Deque;
import java.util.List;

public final class HatcheryMask {
    public static final int CENTER = 107;
    public static final int REACH = 27;
    private static final int[][] DISTANCE = spread(footprint());

    private HatcheryMask() {
    }

    public static int distance(int x, int z) {
        int row = z + REACH;
        int column = x + REACH;
        return row < 0 || row >= DISTANCE.length || column < 0 || column >= DISTANCE.length ? Integer.MAX_VALUE : DISTANCE[row][column];
    }

    private static List<String> footprint() {
        try (InputStream in = HatcheryMask.class.getResourceAsStream("/data/deadmeridian/hatchery/footprint.txt");
                BufferedReader reader = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
            return reader.lines().toList();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static int[][] spread(List<String> rows) {
        int size = rows.size() + 2 * REACH;
        int[][] distance = new int[size][size];
        Deque<int[]> edge = new ArrayDeque<>();
        for (int z = 0; z < size; z++) {
            Arrays.fill(distance[z], Integer.MAX_VALUE);
        }
        for (int z = 0; z < rows.size(); z++) {
            for (int x = 0; x < rows.size(); x++) {
                if (rows.get(z).charAt(x) == '#') {
                    distance[z + REACH][x + REACH] = 0;
                    edge.add(new int[]{x + REACH, z + REACH});
                }
            }
        }
        while (!edge.isEmpty()) {
            int[] cell = edge.poll();
            int next = distance[cell[1]][cell[0]] + 1;
            for (int z = Math.max(0, cell[1] - 1); next < REACH && z <= Math.min(size - 1, cell[1] + 1); z++) {
                for (int x = Math.max(0, cell[0] - 1); x <= Math.min(size - 1, cell[0] + 1); x++) {
                    if (distance[z][x] > next) {
                        distance[z][x] = next;
                        edge.add(new int[]{x, z});
                    }
                }
            }
        }
        return distance;
    }
}
