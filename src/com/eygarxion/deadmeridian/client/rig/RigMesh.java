package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.compat.SodiumVertices;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public final class RigMesh {
    private static final float FINE = 36.0F;
    private static final SodiumVertices FAST = new SodiumVertices();

    public record Slice(float[] quads, byte[] traits) {
    }

    public final Skeleton bones;
    public final Pose pose;
    private final Matrix4f base = new Matrix4f();
    private final Matrix4f bone = new Matrix4f();
    private final Matrix4f back = new Matrix4f();
    private boolean seen;
    private boolean fast;
    private int skip;

    RigMesh(Skeleton bones, Pose pose) {
        this.bones = bones;
        this.pose = pose;
    }

    public static RigMesh load(ResourceManager manager, String name, String texture) {
        Skeleton bones = RigLoader.bones(manager, name, DeadMeridian.id("textures/" + texture + ".png"));
        Pose pose = new Pose(bones);
        pose.build();
        return new RigMesh(bones, pose);
    }

    public Pose loosen() {
        pose.reset();
        return pose;
    }

    public void set() {
        pose.build();
    }

    private void begin(PoseStack stack, float lift, VertexConsumer out) {
        fast = FAST.open(out);
        base.set(stack.last().pose()).translate(0.0F, lift, 0.0F).scale(-Skeleton.UNIT, -Skeleton.UNIT, Skeleton.UNIT);
        seen = RenderSystem.getProjectionMatrix().m33() == 0.0F;
        skip = seen && base.m30() * base.m30() + base.m31() * base.m31() + base.m32() * base.m32() > FINE * FINE ? Skeleton.SMALL : 0;
    }

    void draw(PoseStack stack, float lift, VertexConsumer out, int light, int overlay, int color, boolean onlyGlowing) {
        begin(stack, lift, out);
        for (int i = 0; i < bones.size; i++) {
            base.mul(pose.world(i), bone);
            quads(bones.quads[i], bones.traits[i], out, light, overlay, color, onlyGlowing);
        }
        FAST.close();
    }

    public void draw(PoseStack stack, VertexConsumer out, int light, int overlay, int without) {
        begin(stack, 0.0F, out);
        for (int i = 0; i < bones.size; i++) {
            if (i != without) {
                base.mul(pose.world(i), bone);
                quads(bones.quads[i], bones.traits[i], out, light, overlay, 0xFFFFFFFF, false);
            }
        }
        FAST.close();
    }

    public void part(PoseStack stack, int index, VertexConsumer out, int light, int overlay, int color) {
        if (index >= 0) {
            part(stack, new Slice(bones.quads[index], bones.traits[index]), out, light, overlay, color);
        }
    }

    public void part(PoseStack stack, Slice slice, VertexConsumer out, int light, int overlay, int color) {
        begin(stack, 0.0F, out);
        bone.set(base);
        quads(slice.quads, slice.traits, out, light, overlay, color, false);
        FAST.close();
    }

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
        int abgr = FastColor.ABGR32.fromArgb32(color);
        int normal = (byte) (nx * 127.0F) & 0xFF | ((byte) (ny * 127.0F) & 0xFF) << 8 | ((byte) (nz * 127.0F) & 0xFF) << 16;
        for (int k = 0; k < 4; k++, at += 5) {
            float px = quads[at];
            float py = quads[at + 1];
            float pz = quads[at + 2];
            float vx = bone.m00() * px + bone.m10() * py + bone.m20() * pz + bone.m30();
            float vy = bone.m01() * px + bone.m11() * py + bone.m21() * pz + bone.m31();
            float vz = bone.m02() * px + bone.m12() * py + bone.m22() * pz + bone.m32();
            if (fast) {
                FAST.add(vx, vy, vz, abgr, quads[at + 3], quads[at + 4], overlay, light, normal);
            } else {
                out.addVertex(vx, vy, vz, color, quads[at + 3], quads[at + 4], overlay, light, nx, ny, nz);
            }
        }
    }
}
