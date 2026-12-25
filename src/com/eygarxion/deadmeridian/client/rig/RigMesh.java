package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

/** A skeleton and the way it gets on the screen. Mobs draw all of it, clothes hang one bone at a time on the body of whoever wears them. */
public final class RigMesh {
    /** Beyond this many blocks the smallest cubes are left out. */
    private static final float FINE = 36.0F;

    /** What lies between two heights of one bone. */
    public record Slice(float[] quads, byte[] traits) {
    }

    public final Skeleton bones;
    public final Pose pose;
    private final Matrix4f base = new Matrix4f();
    private final Matrix4f bone = new Matrix4f();
    private final Matrix4f back = new Matrix4f();
    private boolean seen;
    private int skip;

    RigMesh(Skeleton bones, Pose pose) {
        this.bones = bones;
        this.pose = pose;
    }

    /** For things without clips. The texture is only asked where it has holes. */
    public static RigMesh load(ResourceManager manager, String name, String texture) {
        Skeleton bones = RigLoader.bones(manager, name, DeadMeridian.id("textures/" + texture + ".png"));
        Pose pose = new Pose(bones);
        pose.build();
        return new RigMesh(bones, pose);
    }

    /** Forgets all turns, {@link #set} makes the new ones count. */
    public Pose loosen() {
        pose.reset();
        return pose;
    }

    public void set() {
        pose.build();
    }

    /** From model space, upright and looking down -z, to where the renderer has put the model. */
    private void begin(PoseStack stack, float lift) {
        base.set(stack.last().pose()).translate(0.0F, lift, 0.0F).scale(-Skeleton.UNIT, -Skeleton.UNIT, Skeleton.UNIT);
        // with a perspective view the eye is at the origin, so faces that look away from it can be left out
        seen = RenderSystem.getProjectionMatrix().m33() == 0.0F;
        skip = seen && base.m30() * base.m30() + base.m31() * base.m31() + base.m32() * base.m32() > FINE * FINE ? Skeleton.SMALL : 0;
    }

    void draw(PoseStack stack, float lift, VertexConsumer out, int light, int overlay, int color, boolean onlyGlowing) {
        begin(stack, lift);
        for (int i = 0; i < bones.size; i++) {
            base.mul(pose.world(i), bone);
            quads(bones.quads[i], bones.traits[i], out, light, overlay, color, onlyGlowing);
        }
    }

    /** Everything but one bone, or really everything with -1. */
    public void draw(PoseStack stack, VertexConsumer out, int light, int overlay, int without) {
        begin(stack, 0.0F);
        for (int i = 0; i < bones.size; i++) {
            if (i != without) {
                base.mul(pose.world(i), bone);
                quads(bones.quads[i], bones.traits[i], out, light, overlay, 0xFFFFFFFF, false);
            }
        }
    }

    /** One bone with its joint where the stack is now. */
    public void part(PoseStack stack, int index, VertexConsumer out, int light, int overlay, int color) {
        if (index >= 0) {
            part(stack, new Slice(bones.quads[index], bones.traits[index]), out, light, overlay, color);
        }
    }

    public void part(PoseStack stack, Slice slice, VertexConsumer out, int light, int overlay, int color) {
        begin(stack, 0.0F);
        bone.set(base);
        quads(slice.quads, slice.traits, out, light, overlay, color, false);
    }

    /** Cuts a bone where a body bends. The joints are counted downwards from the top one, in pixels, and all pieces reach a little over them. */
    public Slice[] slices(int index, float[] joints, float lap) {
        Slice[] slices = new Slice[joints.length + 1];
        for (int i = 0; i < slices.length; i++) {
            float top = i == 0 ? Float.MAX_VALUE : lap - joints[i - 1];
            float bottom = i == joints.length ? -Float.MAX_VALUE : -lap - joints[i];
            slices[i] = slice(bones.quads[index], bones.traits[index], bottom, top);
        }
        return slices;
    }

    private static Slice slice(float[] quads, byte[] traits, float bottom, float top) {
        List<float[]> kept = new ArrayList<>();
        List<Byte> marks = new ArrayList<>();
        for (int q = 0, at = 0; q < traits.length; q++, at += Skeleton.QUAD) {
            List<float[]> polygon = new ArrayList<>();
            for (int k = 0; k < 4; k++) {
                polygon.add(Arrays.copyOfRange(quads, at + k * 5, at + k * 5 + 5));
            }
            polygon = cut(cut(polygon, top, -1.0F), bottom, 1.0F);
            for (int first = 1; first + 1 < polygon.size(); first += 2) {
                float[] quad = Arrays.copyOfRange(quads, at, at + Skeleton.QUAD);
                int[] corners = {0, first, first + 1, Math.min(first + 2, polygon.size() - 1)};
                for (int k = 0; k < 4; k++) {
                    System.arraycopy(polygon.get(corners[k]), 0, quad, k * 5, 5);
                }
                kept.add(quad);
                marks.add(traits[q]);
            }
        }
        float[] all = new float[kept.size() * Skeleton.QUAD];
        byte[] signs = new byte[kept.size()];
        for (int i = 0; i < signs.length; i++) {
            System.arraycopy(kept.get(i), 0, all, i * Skeleton.QUAD, Skeleton.QUAD);
            signs[i] = marks.get(i);
        }
        return new Slice(all, signs);
    }

    /** What of a polygon is above a height, or below it with -1. */
    private static List<float[]> cut(List<float[]> polygon, float height, float side) {
        List<float[]> left = new ArrayList<>();
        for (int i = 0; i < polygon.size(); i++) {
            float[] from = polygon.get(i);
            float[] to = polygon.get((i + 1) % polygon.size());
            float now = (from[1] - height) * side;
            float next = (to[1] - height) * side;
            if (now >= 0.0F) {
                left.add(from);
            }
            if (now > 0.0F && next < 0.0F || now < 0.0F && next > 0.0F) {
                float[] point = new float[5];
                for (int k = 0; k < 5; k++) {
                    point[k] = from[k] + (to[k] - from[k]) * now / (now - next);
                }
                left.add(point);
            }
        }
        return left;
    }

    /** The foremost point of a bone within a patch of its front. All of it in pixels from the joint, the way a vanilla part counts them: y down, front is negative. */
    public float front(int index, float x0, float x1, float y0, float y1) {
        float best = 0.0F;
        float[] quads = index < 0 ? new float[0] : bones.quads[index];
        for (int at = 0; at < quads.length; at += Skeleton.QUAD) {
            float left = Float.MAX_VALUE;
            float right = -Float.MAX_VALUE;
            float top = Float.MAX_VALUE;
            float bottom = -Float.MAX_VALUE;
            float near = 0.0F;
            for (int k = at; k < at + 20; k += 5) {
                left = Math.min(left, -quads[k]);
                right = Math.max(right, -quads[k]);
                top = Math.min(top, -quads[k + 1]);
                bottom = Math.max(bottom, -quads[k + 1]);
                near = Math.min(near, quads[k + 2]);
            }
            if (quads[at + 22] < -0.5F && left < x1 && right > x0 && top < y1 && bottom > y0) {
                best = Math.min(best, near);
            }
        }
        return best;
    }

    private void quads(float[] quads, byte[] traits, VertexConsumer out, int light, int overlay, int color, boolean onlyGlowing) {
        if (quads.length == 0 || Math.abs(bone.determinant3x3()) < 1.0E-10F) {
            return;
        }
        float ex = 0.0F;
        float ey = 0.0F;
        float ez = 0.0F;
        if (seen) {
            bone.invertAffine(back);
            ex = back.m30();
            ey = back.m31();
            ez = back.m32();
        }
        for (int q = 0, at = 0; q < traits.length; q++, at += Skeleton.QUAD) {
            int trait = traits[q];
            if ((trait & skip) != 0 || onlyGlowing && (trait & Skeleton.GLOWS) == 0) {
                continue;
            }
            float nx = quads[at + 20];
            float ny = quads[at + 21];
            float nz = quads[at + 22];
            if (seen && (trait & Skeleton.HOLES) == 0 && nx * (ex - quads[at]) + ny * (ey - quads[at + 1]) + nz * (ez - quads[at + 2]) <= 0.0F) {
                continue;
            }
            quad(out, quads, at, nx, ny, nz, light, overlay, color);
        }
    }

    private void quad(VertexConsumer out, float[] quads, int at, float x, float y, float z, int light, int overlay, int color) {
        float nx = bone.m00() * x + bone.m10() * y + bone.m20() * z;
        float ny = bone.m01() * x + bone.m11() * y + bone.m21() * z;
        float nz = bone.m02() * x + bone.m12() * y + bone.m22() * z;
        float length = Mth.invSqrt(nx * nx + ny * ny + nz * nz);
        nx *= length;
        ny *= length;
        nz *= length;
        for (int k = 0; k < 4; k++, at += 5) {
            float vx = quads[at];
            float vy = quads[at + 1];
            float vz = quads[at + 2];
            out.addVertex(bone.m00() * vx + bone.m10() * vy + bone.m20() * vz + bone.m30(),
                    bone.m01() * vx + bone.m11() * vy + bone.m21() * vz + bone.m31(),
                    bone.m02() * vx + bone.m12() * vy + bone.m22() * vz + bone.m32(),
                    color, quads[at + 3], quads[at + 4], overlay, light, nx, ny, nz);
        }
    }
}
