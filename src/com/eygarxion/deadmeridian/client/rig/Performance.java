package com.eygarxion.deadmeridian.client.rig;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public final class Performance {
    private static final String[] PARTS = {"hips", "spine", "chest", "head", "arm_l", "arm_r", "elbow_l", "elbow_r", "hand_l", "hand_r", "hip_l",
            "hip_r", "knee_l", "knee_r", "foot_l", "foot_r"};

    private static final float LOW = 6.0F;

    public final Actor performer;
    public final Actor victim;
    private final Actor shade;
    private final List<Actor.Grip> grips = new ArrayList<>();
    private final Matrix4f world = new Matrix4f();
    private final Matrix4f home = new Matrix4f();
    private final JsonObject script;
    private final float[] boxes;
    private final JsonObject fall;
    private final int release;
    private int kill;
    private final Vector3f spot = new Vector3f();
    private Ragdoll doll;
    private int ticks;
    private float drawn = Float.NaN;
    public boolean inside;

    public Performance(JsonObject script, Skeleton puppet, Skeleton body, float performerScale, float victimScale, float crown, float gap,
            float rise, float yaw, float[] boxes) {
        this.script = script;
        performer = new Actor(puppet, Clip.act("performer", script.getAsJsonObject("performer"), puppet, false), performerScale);
        Clip part = Clip.act("victim", script.getAsJsonObject("victim"), body, true);
        victim = new Actor(body, part, victimScale);
        shade = new Actor(body, part, victimScale);
        victim.crown = shade.crown = crown;
        victim.base.translation(0.0F, rise, -gap).rotateY((float) Math.PI);
        shade.base.set(victim.base);
        world.rotationY((float) Math.toRadians(180.0F - yaw));
        home.set(world).invert();
        this.boxes = boxes;
        fall = script.has("fall") && victim.legs.length > 0 && victim.arms.length > 0 ? script.getAsJsonObject("fall") : null;
        for (JsonElement event : script.getAsJsonArray("events")) {
            if (event.getAsJsonArray().get(1).getAsString().equals("kill")) {
                kill = event.getAsJsonArray().get(0).getAsInt();
            }
        }
        release = fall == null ? Integer.MAX_VALUE : fall.get("at").getAsInt();
        if (script.has("grips")) {
            for (JsonElement element : script.getAsJsonArray("grips")) {
                JsonObject grip = element.getAsJsonObject();
                String by = grip.has("by") ? grip.get("by").getAsString() : "";
                boolean held = by.equals("victim");
                boolean own = by.equals("self");
                int bone = (held || own ? puppet : body).find(grip.get("on").getAsString());
                if (bone < 0) {
                    continue;
                }
                JsonArray at = grip.getAsJsonArray("at");
                JsonArray span = grip.getAsJsonArray("span");
                String limb = grip.get("hand").getAsString();
                grips.add(new Actor.Grip(held, own, limb.startsWith("f"), limb.endsWith("r") ? 1 : 0, bone, at.get(0).getAsFloat(),
                        at.get(1).getAsFloat(), at.get(2).getAsFloat(), span.get(0).getAsFloat(), span.get(1).getAsFloat(),
                        grip.has("in") ? grip.get("in").getAsFloat() : 4.0F, grip.has("out") ? grip.get("out").getAsFloat() : 4.0F));
            }
        }
    }

    public int ticks() {
        return ticks;
    }

    public void tick() {
        ticks++;
        drawn = Float.NaN;
        if (ticks < release) {
            return;
        }
        if (doll == null) {
            shade.act(release - 0.5F, release - 0.5F, 0.0F, this::victimFloor);
            victim.act(release, release, 0.0F, this::victimFloor);
            doll = new Ragdoll(victim, world, boxes, number(fall, "hold", 6.0F), number(fall, "limp", 16.0F), number(fall, "legs", 10.0F));
            doll.start(victim.pose, shade.pose, 0.5F, push(fall));
            return;
        }
        shade.act(ticks, ticks, 0.0F, null);
        performer.act(ticks, ticks, 0.0F, this::performerFloor);
        Vector3f guard = performer.point(performer.hips, 0.0F, 0.0F, 0.0F, new Vector3f());
        world.transformPosition(guard);
        guard.y = 0.0F;
        if (fall.has("jolts")) {
            for (JsonElement element : fall.getAsJsonArray("jolts")) {
                if (element.getAsJsonObject().get("at").getAsInt() == ticks) {
                    doll.jolt(push(element.getAsJsonObject()));
                }
            }
        }
        doll.step(shade.pose, guard, 0.2F, 0.7F);
    }

    private float[] push(JsonObject from) {
        float[] push = new float[PARTS.length * 3];
        if (!from.has("push")) {
            return push;
        }
        for (Map.Entry<String, JsonElement> entry : from.getAsJsonObject("push").entrySet()) {
            JsonArray by = entry.getValue().getAsJsonArray();
            world.transformDirection(spot.set(by.get(0).getAsFloat(), by.get(1).getAsFloat(), -by.get(2).getAsFloat()));
            for (int i = 0; i < PARTS.length; i++) {
                if (entry.getKey().equals("all") || PARTS[i].equals(entry.getKey())) {
                    push[i * 3] += spot.x;
                    push[i * 3 + 1] += spot.y;
                    push[i * 3 + 2] += spot.z;
                }
            }
        }
        return push;
    }

    private static float number(JsonObject json, String key, float fallback) {
        return json.has(key) ? json.get(key).getAsFloat() : fallback;
    }

    private float performerFloor(float x, float z) {
        return floor(x, z, 0.0F);
    }

    private float victimFloor(float x, float z) {
        return floor(x, z, victim.base.m31());
    }

    private float floor(float x, float z, float around) {
        world.transformPosition(spot.set(x, 0.0F, z));
        float best = -10.0F;
        for (int b = 0; b < boxes.length; b += 6) {
            if (spot.x >= boxes[b] && spot.x <= boxes[b + 3] && spot.z >= boxes[b + 2] && spot.z <= boxes[b + 5] && boxes[b + 4] <= around + 0.7F) {
                best = Math.max(best, boxes[b + 4]);
            }
        }
        return best < around - 0.7F ? around : best;
    }

    public float tongue(float time, Vector3f into) {
        if (!script.has("tongue")) {
            return 0.0F;
        }
        JsonArray before = null;
        for (JsonElement element : script.getAsJsonArray("tongue")) {
            JsonArray key = element.getAsJsonArray();
            if (key.get(0).getAsFloat() > time) {
                if (before == null) {
                    return 0.0F;
                }
                float part = Ease.ramp(time, before.get(0).getAsFloat(), key.get(0).getAsFloat());
                Vector3f from = end(before, new Vector3f());
                into.set(from.lerp(end(key, into), part));
                return Ease.lerp(part, before.get(1).getAsFloat(), key.get(1).getAsFloat());
            }
            before = key;
        }
        end(before, into);
        return before.get(1).getAsFloat();
    }

    private Vector3f end(JsonArray key, Vector3f into) {
        if (key.size() == 3) {
            return performer.point(performer.arms[key.get(2).getAsString().equals("r") ? 1 : 0].end, 0.0F, 0.0F, 1.0F, into);
        }
        return into.set(key.get(2).getAsFloat() / 16.0F, key.get(3).getAsFloat() / 16.0F, -key.get(4).getAsFloat() / 16.0F);
    }

    public Vector3f victim(float partial) {
        Vector3f at = new Vector3f();
        if (doll != null) {
            home.transformPosition(doll.where(Ragdoll.PELVIS, partial, at));
        } else {
            victim.act(ticks, ticks, 0.0F, this::victimFloor);
            drawn = Float.NaN;
            victim.point(victim.hips < 0 ? victim.chest : victim.hips, 0.0F, 0.0F, 0.0F, at);
        }
        at.y = floor(at.x, at.z, victim.base.m31());
        return at;
    }

    public void frame(float time) {
        if (time == drawn) {
            return;
        }
        drawn = time;
        victim.act(time, time, 0.0F, this::victimFloor);
        if (doll != null && time >= release) {
            doll.draw(Ease.clamp(time - ticks + 1.0F, 0.0F, 1.0F));
        }
        performer.act(time, time, Ease.ramp(time, kill, kill + 14.0F), this::performerFloor);
        performer.gaze(victim.point(victim.head, 0.0F, 3.0F, 0.0F, spot));
        performer.clear();
        for (Actor.Grip grip : grips) {
            if (grip.victim()) {
                victim.grip(grip, performer, time, 0.0F);
            } else {
                performer.grip(grip, grip.own() ? performer : victim, time, grip.own() && inside ? LOW : 0.0F);
            }
        }
    }
}
