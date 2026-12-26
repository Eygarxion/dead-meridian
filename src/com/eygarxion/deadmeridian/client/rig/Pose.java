package com.eygarxion.deadmeridian.client.rig;

import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Arrays;

public final class Pose {
    final Skeleton rig;
    final float[] turn;
    final float[] shift;
    final float[] scale;
    private final Matrix4f[] world;

    Pose(Skeleton rig) {
        this.rig = rig;
        turn = new float[rig.size * 3];
        shift = new float[rig.size * 3];
        scale = new float[rig.size * 3];
        world = new Matrix4f[rig.size];
        for (int i = 0; i < rig.size; i++) {
            world[i] = new Matrix4f();
        }
        reset();
    }

    void reset() {
        Arrays.fill(turn, 0.0F);
        Arrays.fill(shift, 0.0F);
        Arrays.fill(scale, 1.0F);
    }

    public void turn(int bone, float x, float y, float z) {
        add(turn, bone, x, y, z);
    }

    public void shift(int bone, float right, float up, float ahead) {
        add(shift, bone, right, up, -ahead);
    }

    public void scale(int bone, float x, float y, float z) {
        if (bone >= 0) {
            scale[bone * 3] *= x;
            scale[bone * 3 + 1] *= y;
            scale[bone * 3 + 2] *= z;
        }
    }

    public void swell(int bone, float by) {
        scale(bone, by, by, by);
    }

    private static void add(float[] values, int bone, float x, float y, float z) {
        if (bone >= 0) {
            values[bone * 3] += x;
            values[bone * 3 + 1] += y;
            values[bone * 3 + 2] += z;
        }
    }

    void hush(int bone, float share) {
        if (bone >= 0) {
            for (int k = bone * 3; k < bone * 3 + 3; k++) {
                turn[k] *= share;
            }
        }
    }

    float footPitch(int foot) {
        return turn[foot * 3];
    }

    void takeShift(int foot, Rig.Footing into) {
        int k = foot * 3;
        into.stepX = shift[k];
        into.stepY = shift[k + 1];
        into.stepZ = shift[k + 2];
        shift[k] = 0.0F;
        shift[k + 1] = 0.0F;
        shift[k + 2] = 0.0F;
    }

    void build() {
        for (int i = 0; i < rig.size; i++) {
            place(i);
        }
    }

    void place(int bone) {
        Matrix4f matrix = world[bone];
        int parent = rig.parents[bone];
        int k = bone * 3;
        if (parent < 0) {
            matrix.identity();
        } else {
            matrix.set(world[parent]);
        }
        matrix.translate(rig.pivots[k] + shift[k], rig.pivots[k + 1] + shift[k + 1], rig.pivots[k + 2] + shift[k + 2]);
        Skeleton.rotate(matrix, rig.rest[k] + turn[k], rig.rest[k + 1] + turn[k + 1], rig.rest[k + 2] + turn[k + 2]);
        if (scale[k] != 1.0F || scale[k + 1] != 1.0F || scale[k + 2] != 1.0F) {
            matrix.scale(scale[k], scale[k + 1], scale[k + 2]);
        }
    }

    void mix(Pose other, Matrix4f shift, float weight) {
        Matrix4f goal = new Matrix4f();
        Quaternionf from = new Quaternionf();
        Quaternionf to = new Quaternionf();
        Vector3f size = new Vector3f();
        Vector3f sizeGoal = new Vector3f();
        for (int i = 0; i < world.length; i++) {
            Matrix4f now = world[i];
            shift.mul(other.world[i], goal);
            if (weight >= 1.0F) {
                now.set(goal);
                continue;
            }
            now.getNormalizedRotation(from).slerp(goal.getNormalizedRotation(to), weight);
            now.getScale(size).lerp(goal.getScale(sizeGoal), weight);
            float x = Ease.lerp(weight, now.m30(), goal.m30());
            float y = Ease.lerp(weight, now.m31(), goal.m31());
            float z = Ease.lerp(weight, now.m32(), goal.m32());
            now.translationRotateScale(x, y, z, from.x, from.y, from.z, from.w, size.x, size.y, size.z);
        }
    }

    void face(int bone, Quaternionf turn, float weight) {
        if (bone < 0 || weight <= 0.0F) {
            return;
        }
        Matrix4f matrix = world[bone];
        Quaternionf now = matrix.getNormalizedRotation(new Quaternionf()).slerp(turn, Math.min(1.0F, weight));
        matrix.translationRotate(matrix.m30(), matrix.m31(), matrix.m32(), now);
    }

    void hang(int bone, float ahead, float side, float weight) {
        if (bone < 0) {
            return;
        }
        Quaternionf turn = new Quaternionf().rotationZ((float) Math.toRadians(side)).rotateX((float) Math.toRadians(-ahead));
        face(bone, turn.mul(rig.restWorld(bone).getNormalizedRotation(new Quaternionf())), weight);
    }

    public Matrix4f world(int bone) {
        return world[bone];
    }
}
