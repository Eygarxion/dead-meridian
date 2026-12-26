package com.eygarxion.deadmeridian.finisher;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public final class FinisherClips {
    public static final byte SWING = 1;
    public static final byte HIT = 2;
    public static final byte KILL = 3;
    public static final byte STOMP = 4;
    public static final byte THUD = 5;
    public static final byte THROW = 6;
    public static final byte GRAB = 7;
    public static final byte CUT = 8;
    public static final byte STAB = 9;
    public static final byte BURST = 10;

    private static final float PLAYER = 16.0F / 0.9375F;

    private static final Map<String, Byte> EVENTS = Map.ofEntries(
            Map.entry("swing", SWING), Map.entry("hit", HIT), Map.entry("kill", KILL), Map.entry("stomp", STOMP), Map.entry("thud", THUD),
            Map.entry("throw", THROW), Map.entry("grab", GRAB), Map.entry("cut", CUT), Map.entry("stab", STAB), Map.entry("burst", BURST));

    private static final Map<String, List<String>> TYPES = Map.of(
            "", List.of("overhead", "knee_uppercut", "spin", "headbutt"),
            "runner", List.of("knee_kick_side", "runner_escape"),
            "crawler", List.of("crawler_stomp", "crawler_pin"),
            "swollen", List.of("swollen_kick", "swollen_shove"),
            "screamer", List.of("screamer_slam", "screamer_hush"),
            "blind", List.of("blind_distract", "blind_silent"),
            "prowler", List.of("prowler_dodge", "prowler_brace"),
            "spitter", List.of("spitter_chin", "spitter_neck"),
            "snare", List.of("snare_tongue", "snare_under"));

    private static final List<Clip> ALL = new ArrayList<>();
    private static final Map<String, byte[]> GROUPS = new HashMap<>();

    static {
        TYPES.entrySet().stream().sorted(Map.Entry.comparingByKey()).forEach(entry -> {
            byte[] indices = new byte[entry.getValue().size()];
            for (int i = 0; i < indices.length; i++) {
                indices[i] = (byte) ALL.size();
                ALL.add(read(entry.getValue().get(i)));
            }
            GROUPS.put(entry.getKey(), indices);
        });
    }

    private FinisherClips() {
    }

    private static Clip read(String name) {
        String file = "/assets/deadmeridian/finishers/" + name + ".json";
        try (InputStream in = FinisherClips.class.getResourceAsStream(file)) {
            if (in == null) {
                throw new IllegalStateException("missing " + file);
            }
            return new Clip(name, JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    public static Clip get(int index) {
        return ALL.get(Math.max(0, Math.min(ALL.size() - 1, index)));
    }

    public static byte[] forType(String type) {
        return GROUPS.getOrDefault(type, GROUPS.get(""));
    }

    public static final class Clip {
        public final String name;
        public final JsonObject script;
        public final int length;
        public final float gap;
        public final float room;
        public final int[] eventTicks;
        public final byte[] eventTypes;
        public final int kill;
        public final float endSide;
        public final float endAhead;
        public final float endYaw;
        public final float view;
        private final List<float[]> path;
        private final List<float[]> steps;

        Clip(String name, JsonObject script) {
            this.name = name;
            this.script = script;
            length = script.get("length").getAsInt();
            gap = script.get("gap").getAsFloat();
            room = script.has("room") ? script.get("room").getAsFloat() : 2.0F;
            JsonArray events = script.getAsJsonArray("events");
            eventTicks = new int[events.size()];
            eventTypes = new byte[events.size()];
            int kill = length;
            for (int i = 0; i < eventTicks.length; i++) {
                JsonArray event = events.get(i).getAsJsonArray();
                eventTicks[i] = event.get(0).getAsInt();
                eventTypes[i] = EVENTS.get(event.get(1).getAsString());
                if (eventTypes[i] == KILL) {
                    kill = eventTicks[i];
                }
            }
            this.kill = kill;
            JsonArray end = script.has("end") ? script.getAsJsonArray("end") : null;
            endSide = end == null ? 0.0F : end.get(0).getAsFloat() / 16.0F;
            endAhead = end == null ? 0.0F : end.get(1).getAsFloat() / 16.0F;
            endYaw = end == null ? 0.0F : end.get(2).getAsFloat();
            view = script.has("view") ? script.get("view").getAsFloat() : 0.0F;
            path = way(script, "victim", 16.0F);
            steps = way(script, "performer", PLAYER);
        }

        private static List<float[]> way(JsonObject script, String actor, float unit) {
            List<float[]> found = new ArrayList<>();
            for (JsonElement element : script.getAsJsonObject(actor).getAsJsonArray("keys")) {
                JsonObject key = element.getAsJsonObject();
                if (key.has("hips@")) {
                    JsonArray at = key.getAsJsonArray("hips@");
                    found.add(new float[]{key.get("at").getAsFloat(), at.get(0).getAsFloat() / unit, at.get(2).getAsFloat() / unit});
                }
            }
            return found;
        }

        List<float[]> steps() {
            return steps;
        }

        List<float[]> path() {
            return path;
        }

        public float[] victim(float tick) {
            float[] last = {0.0F, 0.0F, 0.0F};
            for (float[] key : path) {
                if (key[0] >= tick) {
                    float part = (tick - last[0]) / Math.max(0.001F, key[0] - last[0]);
                    return new float[]{last[1] + (key[1] - last[1]) * part, last[2] + (key[2] - last[2]) * part};
                }
                last = key;
            }
            return new float[]{last[1], last[2]};
        }
    }
}
