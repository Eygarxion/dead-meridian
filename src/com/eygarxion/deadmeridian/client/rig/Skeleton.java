package com.eygarxion.deadmeridian.client.rig;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Bones and quads of one model, read from a bedrock geometry file. Lengths are model units, 16 to a block.
 * Model space looks down -z with x to the mob's right, so the x axis of the file is turned around on the way in.
 */
public final class Skeleton {
    /** Asks the texture about the pixels under a face: does it have holes, does it glow. */
    public interface Pixels {
        boolean holes(float u0, float v0, float u1, float v1);

        boolean glows(float u0, float v0, float u1, float v1);
    }

    static final float UNIT = 1.0F / 16.0F;
    static final int QUAD = 23;
    static final int HOLES = 1;
    static final int SMALL = 2;
    static final int GLOWS = 4;
    private static final String[] SIDES = {"north", "east", "south", "west", "up", "down"};

    public final int size;
    final String[] names;
    final int[] parents;
    final float[] pivots;
    /** Where the joints are before anything moves. */
    private final float[] joints;
    final float[] rest;
    final float[][] quads;
    final byte[][] traits;
    private final Map<String, Integer> byName = new HashMap<>();
    private final Matrix4f[] restWorld;

    public Skeleton(JsonObject file, Pixels pixels) {
        JsonObject geometry = file.getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject();
        JsonObject description = geometry.getAsJsonObject("description");
        float width = description.get("texture_width").getAsFloat();
        float height = description.get("texture_height").getAsFloat();
        JsonArray bones = geometry.getAsJsonArray("bones");
        size = bones.size();
        names = new String[size];
        parents = new int[size];
        pivots = new float[size * 3];
        rest = new float[size * 3];
        quads = new float[size][];
        traits = new byte[size][];
        float[] at = new float[size * 3];
        joints = at;
        for (int i = 0; i < size; i++) {
            JsonObject bone = bones.get(i).getAsJsonObject();
            names[i] = bone.get("name").getAsString();
            byName.put(names[i], i);
            parents[i] = bone.has("parent") ? byName.get(bone.get("parent").getAsString()) : -1;
            float[] pivot = floats(bone.getAsJsonArray("pivot"));
            at[i * 3] = -pivot[0];
            at[i * 3 + 1] = pivot[1];
            at[i * 3 + 2] = pivot[2];
            for (int k = 0; k < 3; k++) {
                pivots[i * 3 + k] = at[i * 3 + k] - (parents[i] < 0 ? 0.0F : at[parents[i] * 3 + k]);
            }
            if (bone.has("rotation")) {
                System.arraycopy(floats(bone.getAsJsonArray("rotation")), 0, rest, i * 3, 3);
            }
            List<float[]> faces = new ArrayList<>();
            List<Integer> marks = new ArrayList<>();
            if (bone.has("cubes")) {
                for (JsonElement cube : bone.getAsJsonArray("cubes")) {
                    cube(cube.getAsJsonObject(), at, i * 3, width, height, pixels, faces, marks);
                }
            }
            quads[i] = new float[faces.size() * QUAD];
            traits[i] = new byte[faces.size()];
            for (int f = 0; f < faces.size(); f++) {
                System.arraycopy(faces.get(f), 0, quads[i], f * QUAD, QUAD);
                traits[i][f] = marks.get(f).byteValue();
            }
        }
        Pose pose = new Pose(this);
        pose.build();
        restWorld = new Matrix4f[size];
        for (int i = 0; i < size; i++) {
            restWorld[i] = new Matrix4f(pose.world(i));
        }
    }

    private static void cube(JsonObject cube, float[] at, int bone, float width, float height, Pixels pixels, List<float[]> faces, List<Integer> marks) {
        float[] origin = floats(cube.getAsJsonArray("origin"));
        float[] extent = floats(cube.getAsJsonArray("size"));
        float grow = cube.has("inflate") ? cube.get("inflate").getAsFloat() : 0.0F;
        float x0 = -(origin[0] + extent[0]) - grow;
        float y0 = origin[1] - grow;
        float z0 = origin[2] - grow;
        float x1 = -origin[0] + grow;
        float y1 = origin[1] + extent[1] + grow;
        float z1 = origin[2] + extent[2] + grow;
        Matrix4f turn = null;
        if (cube.has("rotation")) {
            float[] r = floats(cube.getAsJsonArray("rotation"));
            float[] p = floats(cube.getAsJsonArray("pivot"));
            turn = rotate(new Matrix4f().translate(-p[0], p[1], p[2]), r[0], r[1], r[2]).translate(p[0], -p[1], -p[2]);
        }
        float[][] corners = {
                {x1, y1, z0, x0, y1, z0, x0, y0, z0, x1, y0, z0, 0, 0, -1},
                {x1, y1, z1, x1, y1, z0, x1, y0, z0, x1, y0, z1, 1, 0, 0},
                {x0, y1, z1, x1, y1, z1, x1, y0, z1, x0, y0, z1, 0, 0, 1},
                {x0, y1, z0, x0, y1, z1, x0, y0, z1, x0, y0, z0, -1, 0, 0},
                {x1, y1, z1, x0, y1, z1, x0, y1, z0, x1, y1, z0, 0, 1, 0},
                {x1, y0, z0, x0, y0, z0, x0, y0, z1, x1, y0, z1, 0, -1, 0}
        };
        float longest = Math.max(extent[0], Math.max(extent[1], extent[2]));
        boolean small = longest < 2.6F || extent[0] * extent[1] * extent[2] < 4.0F;
        JsonObject uv = cube.getAsJsonObject("uv");
        int first = faces.size();
        boolean holes = pixels == null;
        for (int side = 0; side < 6; side++) {
            if (!uv.has(SIDES[side])) {
                continue;
            }
            JsonObject face = uv.getAsJsonObject(SIDES[side]);
            float[] from = floats(face.getAsJsonArray("uv"));
            float[] span = floats(face.getAsJsonArray("uv_size"));
            float[] us = {from[0], from[0] + span[0], from[0] + span[0], from[0]};
            float[] vs = {from[1], from[1], from[1] + span[1], from[1] + span[1]};
            float[] quad = new float[QUAD];
            Vector3f point = new Vector3f();
            for (int k = 0; k < 4; k++) {
                point.set(corners[side][k * 3], corners[side][k * 3 + 1], corners[side][k * 3 + 2]);
                if (turn != null) {
                    turn.transformPosition(point);
                }
                int o = (3 - k) * 5;
                quad[o] = point.x - at[bone];
                quad[o + 1] = point.y - at[bone + 1];
                quad[o + 2] = point.z - at[bone + 2];
                quad[o + 3] = us[k] / width;
                quad[o + 4] = vs[k] / height;
            }
            point.set(corners[side][12], corners[side][13], corners[side][14]);
            if (turn != null) {
                turn.transformDirection(point);
            }
            quad[20] = point.x;
            quad[21] = point.y;
            quad[22] = point.z;
            holes |= pixels != null && pixels.holes(us[0] / width, vs[0] / height, us[2] / width, vs[2] / height);
            boolean glows = pixels == null || pixels.glows(us[0] / width, vs[0] / height, us[2] / width, vs[2] / height);
            faces.add(quad);
            marks.add((small ? SMALL : 0) | (glows ? GLOWS : 0));
        }
        if (holes) {
            // the inside of a torn cube shows, so none of its faces may be skipped
            for (int f = first; f < marks.size(); f++) {
                marks.set(f, marks.get(f) | HOLES);
            }
        }
    }

    /** Turns by file angles, in degrees: z, then y, then x, with x and y running the other way than in java. */
    static Matrix4f rotate(Matrix4f matrix, float x, float y, float z) {
        return matrix.rotateZYX((float) Math.toRadians(z), (float) Math.toRadians(-y), (float) Math.toRadians(-x));
    }

    private static float[] floats(JsonArray array) {
        float[] values = new float[array.size()];
        for (int i = 0; i < values.length; i++) {
            values[i] = array.get(i).getAsFloat();
        }
        return values;
    }

    public float joint(int bone, int axis) {
        return joints[bone * 3 + axis];
    }

    /** The index of a bone, or -1 when this model has none of that name. */
    public int find(String name) {
        return byName.getOrDefault(name, -1);
    }

    public String name(int bone) {
        return names[bone];
    }

    Matrix4f restWorld(int bone) {
        return restWorld[bone];
    }

    boolean under(int bone, int ancestor) {
        for (int at = bone; at >= 0; at = parents[at]) {
            if (at == ancestor) {
                return true;
            }
        }
        return false;
    }
}
