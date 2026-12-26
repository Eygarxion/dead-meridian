package com.eygarxion.deadmeridian.client.render;

import com.mojang.blaze3d.vertex.VertexConsumer;
import org.joml.Matrix4f;

public final class ClipConsumer implements VertexConsumer {
    private static final int X = 0;
    private static final int Y = 1;
    private static final int Z = 2;
    private static final int U = 3;
    private static final int V = 4;
    private static final int NX = 5;
    private static final int NY = 6;
    private static final int NZ = 7;
    private static final int SIDE = 8;
    private static final int SIZE = 9;

    private final float[][] quad = new float[4][SIZE];
    private final float[][] polygon = new float[8][SIZE];
    private final Matrix4f inverse = new Matrix4f();
    private VertexConsumer out;
    private float a;
    private float b;
    private float c;
    private float d;
    private int count;
    private int color;
    private int overlay;
    private int light;

    public ClipConsumer begin(VertexConsumer out, Matrix4f pose, float plane, boolean upper) {
        inverse.set(pose).invert();
        float way = upper ? -1.0F : 1.0F;
        return begin(out, way * inverse.m01(), way * inverse.m11(), way * inverse.m21(), way * (inverse.m31() - plane));
    }

    public ClipConsumer begin(VertexConsumer out, float a, float b, float c, float d) {
        this.out = out;
        this.a = a;
        this.b = b;
        this.c = c;
        this.d = d;
        count = 0;
        return this;
    }

    @Override
    public void addVertex(float x, float y, float z, int color, float u, float v, int overlay, int light, float nx, float ny, float nz) {
        this.color = color;
        this.overlay = overlay;
        this.light = light;
        store(x, y, z, u, v, nx, ny, nz);
    }

    @Override
    public VertexConsumer addVertex(float x, float y, float z) {
        float[] vertex = quad[count];
        vertex[X] = x;
        vertex[Y] = y;
        vertex[Z] = z;
        return this;
    }

    @Override
    public VertexConsumer setColor(int red, int green, int blue, int alpha) {
        color = alpha << 24 | red << 16 | green << 8 | blue;
        return this;
    }

    @Override
    public VertexConsumer setUv(float u, float v) {
        quad[count][U] = u;
        quad[count][V] = v;
        return this;
    }

    @Override
    public VertexConsumer setUv1(int u, int v) {
        overlay = u & 0xFFFF | v << 16;
        return this;
    }

    @Override
    public VertexConsumer setUv2(int u, int v) {
        light = u & 0xFFFF | v << 16;
        return this;
    }

    @Override
    public VertexConsumer setNormal(float x, float y, float z) {
        float[] vertex = quad[count];
        store(vertex[X], vertex[Y], vertex[Z], vertex[U], vertex[V], x, y, z);
        return this;
    }

    private void store(float x, float y, float z, float u, float v, float nx, float ny, float nz) {
        float[] vertex = quad[count];
        vertex[X] = x;
        vertex[Y] = y;
        vertex[Z] = z;
        vertex[U] = u;
        vertex[V] = v;
        vertex[NX] = nx;
        vertex[NY] = ny;
        vertex[NZ] = nz;
        vertex[SIDE] = a * x + b * y + c * z + d;
        if (++count == 4) {
            count = 0;
            clip();
        }
    }

    private void clip() {
        int size = 0;
        for (int i = 0; i < 4; i++) {
            float[] current = quad[i];
            float[] next = quad[(i + 1) % 4];
            boolean inside = current[SIDE] >= -1.0E-5F;
            if (inside) {
                System.arraycopy(current, 0, polygon[size++], 0, SIZE);
            }
            if (inside != next[SIDE] >= -1.0E-5F) {
                float t = current[SIDE] / (current[SIDE] - next[SIDE]);
                float[] cut = polygon[size++];
                for (int k = 0; k < SIZE; k++) {
                    cut[k] = current[k] + (next[k] - current[k]) * t;
                }
            }
        }
        for (int first = 1; first + 1 < size; first += 2) {
            emit(polygon[0]);
            emit(polygon[first]);
            emit(polygon[first + 1]);
            emit(polygon[Math.min(first + 2, size - 1)]);
        }
    }

    private void emit(float[] vertex) {
        out.addVertex(vertex[X], vertex[Y], vertex[Z], color, vertex[U], vertex[V], overlay, light, vertex[NX], vertex[NY], vertex[NZ]);
    }
}
