package com.eygarxion.deadmeridian.entity;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.util.RandomSource;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public final class SurvivorLines {
    private static final Map<String, List<String>> CATEGORIES = new HashMap<>();
    private static final Map<String, List<String>> MALE = new HashMap<>();
    private static final Map<String, List<String>> CHILD = new HashMap<>();
    private static final Map<String, Integer> DURATION = new HashMap<>();

    static {
        try (InputStream in = SurvivorLines.class.getResourceAsStream("/data/deadmeridian/survivor/lines.json")) {
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            root.getAsJsonObject("categories").entrySet().forEach(e -> {
                List<String> keys = new ArrayList<>();
                e.getValue().getAsJsonArray().forEach(k -> keys.add(k.getAsString()));
                CATEGORIES.put(e.getKey(), keys);
            });
            if (root.has("male_categories")) {
                root.getAsJsonObject("male_categories").entrySet().forEach(e -> {
                    List<String> keys = new ArrayList<>();
                    e.getValue().getAsJsonArray().forEach(k -> keys.add(k.getAsString()));
                    MALE.put(e.getKey(), keys);
                });
            }
            root.getAsJsonObject("child_categories").entrySet().forEach(e -> {
                List<String> keys = new ArrayList<>();
                e.getValue().getAsJsonArray().forEach(k -> keys.add(k.getAsString()));
                CHILD.put(e.getKey(), keys);
            });
            root.getAsJsonObject("duration").entrySet().forEach(e -> DURATION.put(e.getKey(), e.getValue().getAsInt()));
        } catch (Exception e) {
            throw new IllegalStateException("Missing survivor lines", e);
        }
    }

    private SurvivorLines() {
    }

    public static String pick(String category, RandomSource random) {
        return pick(category, random, false);
    }

    public static String pick(String category, RandomSource random, boolean male) {
        List<String> keys = (male ? MALE : CATEGORIES).get(category);
        return keys == null || keys.isEmpty() ? null : keys.get(random.nextInt(keys.size()));
    }

    public static String pickChild(String category, RandomSource random) {
        List<String> keys = CHILD.get(category);
        return keys == null || keys.isEmpty() ? null : keys.get(random.nextInt(keys.size()));
    }

    public static boolean hasChild(String category) {
        List<String> keys = CHILD.get(category);
        return keys != null && !keys.isEmpty();
    }

    public static int duration(String key) {
        return DURATION.getOrDefault(key, 50);
    }
}
