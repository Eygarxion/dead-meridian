package com.eygarxion.deadmeridian.client.rig;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class Clip {
    static final int TURN = 0;
    static final int SHIFT = 1;
    static final int SCALE = 2;
    static final int REACH = 3;
    static final int FEET = 4;
    static final int HANDS = 5;
    static final int PLANT = 6;
    static final int GAZE = 7;
    private static final String[] ENDS = {"hand_l", "hand_r", "foot_l", "foot_r"};

    static final class Hold {
        float feet;
        float hands;
        final float[] reach = new float[3 * ENDS.length];
        final float[] plant = new float[2];
        float gaze;

        void reset(float feet) {
            this.feet = feet;
            hands = 0.0F;
        }

        void open() {
            Arrays.fill(reach, 0.0F);
            Arrays.fill(plant, 1.0F);
            gaze = 0.0F;
        }
    }

    static final class Track {
        final int bone;
        final int kind;
        final float[] times;
        final float[] values;
        final float[] slopes;
        final byte[] ease;
        final float late;

        Track(int bone, int kind, float late, List<float[]> keys) {
            this.bone = bone;
            this.kind = kind;
            this.late = late;
            int count = keys.size();
            times = new float[count];
            values = new float[count * 3];
            slopes = new float[count * 3];
            ease = new byte[count];
            for (int i = 0; i < count; i++) {
                float[] key = keys.get(i);
                times[i] = key[0];
                ease[i] = (byte) key[4];
                System.arraycopy(key, 1, values, i * 3, 3);
            }
            for (int i = 1; i < count - 1; i++) {
                float before = times[i] - times[i - 1];
                float after = times[i + 1] - times[i];
                for (int k = 0; k < 3; k++) {
                    float d0 = (values[i * 3 + k] - values[i * 3 - 3 + k]) / before;
                    float d1 = (values[i * 3 + 3 + k] - values[i * 3 + k]) / after;
                    if (d0 * d1 > 0.0F) {
                        float w0 = 2.0F * after + before;
                        float w1 = after + 2.0F * before;
                        slopes[i * 3 + k] = (w0 + w1) / (w0 / d0 + w1 / d1);
                    }
                }
            }
        }

        float at(float time, int k) {
            int last = times.length - 1;
            if (time <= times[0]) {
                return values[k];
            }
            if (time >= times[last]) {
                return values[last * 3 + k];
            }
            int i = 1;
            while (times[i] < time) {
                i++;
            }
            float span = times[i] - times[i - 1];
            float u = (time - times[i - 1]) / span;
            float a = values[i * 3 - 3 + k];
            float b = values[i * 3 + k];
            if (ease[i] != 0) {
                return a + (b - a) * Ease.of(ease[i], u);
            }
            float u2 = u * u;
            float u3 = u2 * u;
            return a * (2.0F * u3 - 3.0F * u2 + 1.0F) + b * (3.0F * u2 - 2.0F * u3)
                    + span * (slopes[i * 3 - 3 + k] * (u3 - 2.0F * u2 + u) + slopes[i * 3 + k] * (u3 - u2));
        }
    }

    public final String name;
    public final float length;
    final float in;
    final float out;
    final boolean loop;
    final boolean hold;
    final boolean added;
    final Track[] tracks;

    private Clip(String name, JsonObject json, Skeleton rig, boolean shared, boolean slack) {
        this.name = name;
        length = json.get("length").getAsFloat();
        in = number(json, "in", 2.0F);
        out = number(json, "out", 4.0F);
        loop = flag(json, "loop");
        hold = flag(json, "hold");
        added = flag(json, "added");
        Map<String, List<float[]>> byBone = new LinkedHashMap<>();
        for (JsonElement element : json.getAsJsonArray("keys")) {
            JsonObject key = element.getAsJsonObject();
            float time = key.get("at").getAsFloat();
            int ease = key.has("ease") ? Ease.byName(key.get("ease").getAsString()) : 0;
            for (Map.Entry<String, JsonElement> entry : key.entrySet()) {
                String bone = entry.getKey();
                if (bone.equals("at") || bone.equals("ease")) {
                    continue;
                }
                float[] value = value(entry.getValue());
                if (bone.contains("*")) {
                    boolean shift = bone.endsWith("@") || bone.endsWith("!");
                    float side = bone.endsWith("#") ? 1.0F : -1.0F;
                    write(byBone, bone.replace('*', 'r'), time, ease, value[0], value[1], value[2]);
                    write(byBone, bone.replace('*', 'l'), time, ease, shift ? -value[0] : value[0], shift ? value[1] : side * value[1],
                            shift ? value[2] : side * value[2]);
                } else {
                    write(byBone, bone, time, ease, value[0], value[1], value[2]);
                }
            }
        }
        List<Track> found = new ArrayList<>();
        byBone.forEach((bone, keys) -> {
            char last = bone.charAt(bone.length() - 1);
            int kind = switch (last) {
                case '@' -> SHIFT;
                case '#' -> SCALE;
                case '!' -> REACH;
                default -> bone.equals("feet") ? FEET : bone.equals("hands") ? HANDS : bone.startsWith("plant") ? PLANT : bone.equals("gaze") ? GAZE
                        : TURN;
            };
            String of = kind == SHIFT || kind == SCALE || kind == REACH ? bone.substring(0, bone.length() - 1) : bone;
            int index = switch (kind) {
                case REACH -> List.of(ENDS).indexOf(of);
                case PLANT -> bone.equals("plant_r") ? 1 : 0;
                case FEET, HANDS, GAZE -> 0;
                default -> rig.find(of);
            };
            if (index < 0) {
                if (shared) {
                    return;
                }
                throw new IllegalArgumentException("clip " + name + " moves an unknown bone: " + bone);
            }
            if (keys.get(0)[0] > 0.0F && (kind != REACH || index > 1)) {
                float rest = kind == SCALE || kind == FEET || kind == PLANT ? 1.0F : 0.0F;
                keys.add(0, new float[]{0.0F, rest, rest, rest, 0.0F});
            }
            found.add(new Track(index, kind, slack && kind == TURN ? late(of) : 0.0F, keys));
        });
        tracks = found.toArray(new Track[0]);
    }

    private static void write(Map<String, List<float[]>> bones, String bone, float time, int ease, float x, float y, float z) {
        bones.computeIfAbsent(bone, b -> new ArrayList<>()).add(new float[]{time, x, y, z, ease});
    }

    private static float[] value(JsonElement element) {
        if (element.isJsonArray()) {
            JsonArray array = element.getAsJsonArray();
            return new float[]{array.get(0).getAsFloat(), array.get(1).getAsFloat(), array.get(2).getAsFloat()};
        }
        float one = element.getAsFloat();
        return new float[]{one, one, one};
    }

    private static float number(JsonObject json, String key, float fallback) {
        return json.has(key) ? json.get(key).getAsFloat() : fallback;
    }

    private static boolean flag(JsonObject json, String key) {
        return json.has(key) && json.get(key).getAsBoolean();
    }

    public static Map<String, Clip> read(JsonObject file, Skeleton rig) {
        Map<String, Clip> clips = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> entry : file.entrySet()) {
            clips.put(entry.getKey(), new Clip(entry.getKey(), entry.getValue().getAsJsonObject(), rig, false, false));
        }
        return clips;
    }

    static Clip act(String name, JsonObject part, Skeleton rig, boolean slack) {
        return new Clip(name, part, rig, true, slack);
    }

    private static float late(String bone) {
        return switch (bone.charAt(bone.length() - 2) == '_' ? bone.substring(0, bone.length() - 2) : bone) {
            case "neck", "arm" -> 0.7F;
            case "head", "fore" -> 1.4F;
            case "jaw", "hand" -> 2.2F;
            default -> 0.0F;
        };
    }

    void lay(Pose pose, float time, float weight, Hold hold) {
        if (loop && time < 0.0F) {
            time += length;
        }
        for (Track track : tracks) {
            float x = track.at(time - track.late, 0);
            float y = track.at(time - track.late, 1);
            float z = track.at(time - track.late, 2);
            if (track.kind >= REACH) {
                switch (track.kind) {
                    case FEET -> hold.feet += (x - hold.feet) * weight;
                    case HANDS -> hold.hands += (x - hold.hands) * weight;
                    case PLANT -> hold.plant[track.bone] = x;
                    case GAZE -> hold.gaze = x;
                    default -> {
                        hold.reach[track.bone * 3] = x;
                        hold.reach[track.bone * 3 + 1] = y;
                        hold.reach[track.bone * 3 + 2] = -z;
                    }
                }
                continue;
            }
            int k = track.bone * 3;
            if (track.kind == SCALE) {
                pose.scale(track.bone, 1.0F + (x - 1.0F) * weight, 1.0F + (y - 1.0F) * weight, 1.0F + (z - 1.0F) * weight);
                continue;
            }
            float[] into = track.kind == SHIFT ? pose.shift : pose.turn;
            z = track.kind == SHIFT ? -z : z;
            float keep = added ? 1.0F : 1.0F - weight;
            into[k] = into[k] * keep + x * weight;
            into[k + 1] = into[k + 1] * keep + y * weight;
            into[k + 2] = into[k + 2] * keep + z * weight;
        }
    }
}
