package com.eygarxion.deadmeridian.client.rig;

import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Arrays;

final class Ragdoll {
    static final int PELVIS = 0;
    static final int SPINE = 1;
    static final int CHEST = 2;
    static final int HEAD = 3;
    static final int ARM = 4;
    static final int ELBOW = 6;
    static final int HAND = 8;
    static final int HIP = 10;
    static final int KNEE = 12;
    static final int FOOT = 14;
    static final int COUNT = 16;
    private static final int SPLIT = 5;
    private static final int TURNS = 5;
    private static final float GRAVITY = 0.046F;
    private static final float DULL = 0.5F;
    private static final float SLOW = 0.007F;
    private static final float STICK = 0.05F;
    private static final float[] LIGHT = {0.45F, 0.5F, 0.55F, 0.9F, 0.7F, 0.7F, 1.6F, 1.6F, 2.2F, 2.2F, 0.6F, 0.6F, 1.2F, 1.2F, 1.7F, 1.7F};

    private record Rod(int a, int b, float shortest, float longest, float firm) {
    }

    private final Actor actor;
    private final Rod[] rods;
    private final float[] boxes;
    private final float[] back = new float[COUNT];
    private final float[] front = new float[COUNT];
    private final Vector3f[] at = points();
    private final Vector3f[] was = points();
    private final Vector3f[] before = points();
    private final Vector3f[] from = points();
    private final Vector3f[] goal = points();
    private final Vector3f[] touch = points();
    private final Vector3f[] axes = {new Vector3f(), new Vector3f(), new Vector3f(), new Vector3f()};
    private final Vector3f[] axesBefore = {new Vector3f(), new Vector3f(), new Vector3f(), new Vector3f()};
    private final Matrix4f world = new Matrix4f();
    private final Matrix4f home = new Matrix4f();
    private final Quaternionf[] rest = {new Quaternionf(), new Quaternionf(), new Quaternionf(), new Quaternionf(), new Quaternionf()};
    private final float[] shove = new float[COUNT * 3];
    private final float[] begun;
    private float settled;
    private float strict;
    private final float hold;
    private final float limp;
    private final float legs;
    private int age;
    private float still;

    private final Vector3f u = new Vector3f();
    private final Vector3f v = new Vector3f();
    private final Vector3f w = new Vector3f();
    private final Vector3f n = new Vector3f();
    private final Matrix3f frame = new Matrix3f();
    private final Matrix3f other = new Matrix3f();

    Ragdoll(Actor actor, Matrix4f world, float[] boxes, float hold, float limp, float legs) {
        this.actor = actor;
        this.boxes = boxes;
        this.hold = hold;
        this.limp = limp;
        this.legs = legs;
        this.world.set(world).mul(actor.base);
        home.set(this.world).invert();
        Vector3f[] spot = points();
        Pose still = new Pose(actor.bones);
        still.build();
        read(still, spot);
        girth(still, spot);
        float k = actor.unit();
        rods = new Rod[]{
                rod(spot, PELVIS, SPINE, 1, 1, 1), rod(spot, SPINE, CHEST, 1, 1, 1), rod(spot, CHEST, HEAD, 1, 1, 1),
                rod(spot, SPINE, ARM, 1, 1, 1), rod(spot, SPINE, ARM + 1, 1, 1, 1), rod(spot, CHEST, ARM, 1, 1, 1),
                rod(spot, CHEST, ARM + 1, 1, 1, 1), rod(spot, ARM, ARM + 1, 1, 1, 1), rod(spot, PELVIS, HIP, 1, 1, 1),
                rod(spot, PELVIS, HIP + 1, 1, 1, 1), rod(spot, HIP, HIP + 1, 1, 1, 1), rod(spot, SPINE, HIP, 1, 1, 1),
                rod(spot, SPINE, HIP + 1, 1, 1, 1), rod(spot, ARM, ELBOW, 1, 1, 1), rod(spot, ARM + 1, ELBOW + 1, 1, 1, 1),
                rod(spot, ELBOW, HAND, 1, 1, 1), rod(spot, ELBOW + 1, HAND + 1, 1, 1, 1), rod(spot, HIP, KNEE, 1, 1, 1),
                rod(spot, HIP + 1, KNEE + 1, 1, 1, 1), rod(spot, KNEE, FOOT, 1, 1, 1), rod(spot, KNEE + 1, FOOT + 1, 1, 1, 1),
                rod(spot, PELVIS, CHEST, 0.9F, 1.0F, 0.7F), rod(spot, HIP, ARM, 0.84F, 1.06F, 0.5F),
                rod(spot, HIP + 1, ARM + 1, 0.84F, 1.06F, 0.5F), rod(spot, HIP, ARM + 1, 0.86F, 1.06F, 0.5F),
                rod(spot, HIP + 1, ARM, 0.86F, 1.06F, 0.5F), rod(spot, HEAD, SPINE, 0.88F, 1.0F, 0.6F), rod(spot, HEAD, ARM, 0.78F, 1.25F, 0.5F),
                rod(spot, HEAD, ARM + 1, 0.78F, 1.25F, 0.5F), gap(HIP, FOOT, 0.45F * actor.legs[0].reach * k),
                gap(HIP + 1, FOOT + 1, 0.45F * actor.legs[0].reach * k), gap(ARM, HAND, 0.4F * actor.arms[0].reach * k),
                gap(ARM + 1, HAND + 1, 0.4F * actor.arms[0].reach * k), gap(KNEE, KNEE + 1, 3.4F * k), gap(FOOT, FOOT + 1, 3.8F * k),
                gap(KNEE, CHEST, 7.0F * k), gap(KNEE + 1, CHEST, 7.0F * k), gap(ELBOW, SPINE, 5.4F * k), gap(ELBOW + 1, SPINE, 5.4F * k),
                gap(HAND, SPINE, 5.0F * k), gap(HAND + 1, SPINE, 5.0F * k), gap(HAND, PELVIS, 4.6F * k), gap(HAND + 1, PELVIS, 4.6F * k),
                gap(HAND, HEAD, 5.4F * k), gap(HAND + 1, HEAD, 5.4F * k)
        };
        begun = new float[rods.length];
    }

    private static Vector3f[] points() {
        Vector3f[] all = new Vector3f[COUNT];
        for (int i = 0; i < COUNT; i++) {
            all[i] = new Vector3f();
        }
        return all;
    }

    private static Rod rod(Vector3f[] spot, int a, int b, float shortest, float longest, float firm) {
        float length = spot[a].distance(spot[b]);
        return new Rod(a, b, length * shortest, length * longest, firm);
    }

    private static Rod gap(int a, int b, float shortest) {
        return new Rod(a, b, shortest, Float.MAX_VALUE, 0.6F);
    }

    private void read(Pose pose, Vector3f[] into) {
        joint(pose, actor.hips, 0.0F, into[PELVIS]);
        joint(pose, actor.chest, 0.0F, into[SPINE]);
        joint(pose, actor.neck, 0.0F, into[CHEST]);
        joint(pose, actor.head, 4.0F * actor.crown, into[HEAD]);
        for (int s = 0; s < 2; s++) {
            joint(pose, actor.arms[s].upper, 0.0F, into[ARM + s]);
            joint(pose, actor.arms[s].lower, 0.0F, into[ELBOW + s]);
            joint(pose, actor.arms[s].end, 0.0F, into[HAND + s]);
            joint(pose, actor.legs[s].upper, 0.0F, into[HIP + s]);
            joint(pose, actor.legs[s].lower, 0.0F, into[KNEE + s]);
            joint(pose, actor.legs[s].end, 0.0F, into[FOOT + s]);
        }
    }

    private void joint(Pose pose, int bone, float up, Vector3f into) {
        pose.world(bone).transformPosition(into.set(0.0F, up, 0.0F)).mul(actor.unit());
        world.transformPosition(into);
    }

    private void girth(Pose still, Vector3f[] spot) {
        float k = actor.unit();
        Skeleton bones = actor.bones;
        float[] deep = {2.0F, 2.0F, 2.0F};
        float[] flat = {2.0F, 2.0F, 2.0F};
        int[] trunk = {actor.hips, actor.waist, actor.chest};
        for (int i = 0; i < 3; i++) {
            float[] quads = trunk[i] < 0 ? new float[0] : bones.quads[trunk[i]];
            if (quads.length == 0) {
                continue;
            }
            float[] z = new float[quads.length / Skeleton.QUAD * 4];
            for (int q = 0; q < z.length; q++) {
                int o = q / 4 * Skeleton.QUAD + q % 4 * 5;
                still.world(trunk[i]).transformPosition(u.set(quads[o], quads[o + 1], quads[o + 2]));
                float t = spineZ(still, u.y);
                z[q] = u.z - t;
            }
            Arrays.sort(z);
            deep[i] = Math.max(1.6F, z[(int) (z.length * 0.88F)]);
            flat[i] = Math.max(1.6F, -z[(int) (z.length * 0.12F)]);
        }
        Arrays.fill(back, 2.0F * k);
        Arrays.fill(front, 2.0F * k);
        for (int i = 0; i < 3; i++) {
            back[PELVIS + i] = deep[i] * k;
            front[PELVIS + i] = flat[i] * k;
        }
        for (int s = 0; s < 2; s++) {
            back[HIP + s] = Math.min(back[PELVIS], 2.6F * k);
            front[HIP + s] = Math.min(front[PELVIS], 2.6F * k);
            back[ARM + s] = Math.min(back[CHEST], 2.4F * k);
            front[ARM + s] = Math.min(front[CHEST], 2.4F * k);
            back[HAND + s] = front[HAND + s] = 1.8F * k;
        }
        back[HEAD] = front[HEAD] = 3.9F * k * actor.crown;
    }

    private float spineZ(Pose still, float y) {
        float low = still.world(actor.hips).m31();
        float high = still.world(actor.neck).m31();
        float t = Ease.clamp((y - low) / Math.max(0.1F, high - low), 0.0F, 1.0F);
        return Ease.lerp(t, still.world(actor.hips).m32(), still.world(actor.neck).m32());
    }

    void start(Pose now, Pose earlier, float span, float[] push) {
        System.arraycopy(push, 0, shove, 0, shove.length);
        read(now, at);
        read(earlier, was);
        for (int i = 0; i < rods.length; i++) {
            begun[i] = at[rods[i].a].distance(at[rods[i].b]);
        }
        for (int i = 0; i < COUNT; i++) {
            before[i].set(at[i]);
            goal[i].set(at[i]);
            u.set(at[i]).sub(was[i]).div(span * SPLIT);
            u.add(push[i * 3] / SPLIT, push[i * 3 + 1] / SPLIT, push[i * 3 + 2] / SPLIT);
            was[i].set(at[i]).sub(u);
        }
        for (int i = 0; i < 4; i++) {
            Limb limb = i < 2 ? actor.arms[i] : actor.legs[i - 2];
            world.transformDirection(limb.axis(now, axes[i])).normalize();
            axesBefore[i].set(axes[i]);
        }
        int[] trunk = {actor.hips, actor.waist, actor.chest, actor.neck, actor.head};
        for (int i = 0; i < 5; i++) {
            if (trunk[i] >= 0) {
                lean(at, i, frame);
                other.set(world).mul(new Matrix3f(now.world(trunk[i]))).getNormalizedRotation(rest[i]);
                rest[i].premul(frame.getNormalizedRotation(new Quaternionf()).conjugate());
            }
        }
    }

    private void lean(Vector3f[] p, int part, Matrix3f into) {
        float share = switch (part) {
            case 0 -> 0.0F;
            case 1 -> 0.5F;
            default -> 1.0F;
        };
        u.set(p[HIP + 1]).sub(p[HIP]).normalize().mul(1.0F - share);
        u.add(v.set(p[ARM + 1]).sub(p[ARM]).normalize().mul(share));
        w.set(p[SPINE]).sub(p[PELVIS]).normalize().mul(1.0F - share).add(v.set(p[CHEST]).sub(p[SPINE]).normalize().mul(share));
        if (part > 2) {
            v.set(p[HEAD]).sub(p[CHEST]).normalize();
            w.lerp(v, part == 3 ? 0.45F : 1.0F);
        }
        w.normalize();
        u.sub(v.set(w).mul(u.dot(w))).normalize();
        v.set(u).cross(w);
        into.set(u, w, v);
    }

    void jolt(float[] push) {
        for (int i = 0; i < COUNT; i++) {
            was[i].sub(push[i * 3] / SPLIT, push[i * 3 + 1] / SPLIT, push[i * 3 + 2] / SPLIT);
        }
        still = 0.0F;
        age = Math.min(age, 14);
    }

    void step(Pose act, Vector3f guard, float guardWide, float guardHigh) {
        for (int i = 0; i < COUNT; i++) {
            before[i].set(at[i]);
        }
        for (int i = 0; i < 4; i++) {
            axesBefore[i].set(axes[i]);
        }
        for (int i = 0; i < COUNT; i++) {
            from[i].set(goal[i]);
        }
        read(act, goal);
        for (int i = 0; i < COUNT; i++) {
            goal[i].add(shove[i * 3] * (age + 1), shove[i * 3 + 1] * (age + 1), shove[i * 3 + 2] * (age + 1));
        }
        float grip = fade(hold);
        grip = 0.4F * grip * grip;
        float last = 0.004F * (1.0F - Ease.ramp(age, 8.0F, 24.0F));
        float tone = 0.3F * fade(limp) + last;
        float stand = 0.4F * fade(legs) + last;
        float calm = Ease.ramp(age, 18.0F, 46.0F);
        settled = Ease.ramp(age, 2.0F, 36.0F);
        strict = 1.0F - 0.9F * Ease.ramp(age, 9.0F, 24.0F);
        for (int s = 0; s < SPLIT; s++) {
            for (int i = 0; i < COUNT; i++) {
                u.set(at[i]).sub(was[i]).mul(0.994F - 0.06F * calm);
                was[i].set(at[i]);
                at[i].add(u);
                at[i].y -= GRAVITY / (SPLIT * SPLIT) * (1.0F - grip * 1.6F);
                if (grip > 0.0F) {
                    at[i].lerp(u.set(from[i]).lerp(goal[i], (s + 1.0F) / SPLIT), grip);
                }
            }
            tense(tone, stand);
            for (Vector3f way : touch) {
                way.zero();
            }
            for (int t = 0; t < TURNS; t++) {
                for (int i = 0; i < rods.length; i++) {
                    pull(rods[i], begun[i]);
                }
                hinges();
                for (int i = 0; i < COUNT; i++) {
                    out(i);
                    if (guard != null) {
                        shun(i, guard, guardWide, guardHigh);
                    }
                }
            }
            for (int i = 0; i < COUNT; i++) {
                rub(i);
            }
        }
        float moved = 0.0F;
        for (int i = 0; i < COUNT; i++) {
            float dx = at[i].x - before[i].x;
            float dz = at[i].z - before[i].z;
            float slide = (float) Math.sqrt(dx * dx + dz * dz);
            if (touch[i].lengthSquared() > 0.1F && slide < STICK) {
                float hold = 0.7F * (1.0F - slide / STICK);
                at[i].sub(dx * hold, 0.0F, dz * hold);
                was[i].sub(dx * hold, 0.0F, dz * hold);
            }
            moved += at[i].distance(before[i]) / COUNT;
        }
        still = Ease.clamp(still + (age > 14 && moved < 0.026F + 0.06F * Ease.ramp(age, 22.0F, 44.0F) ? 0.09F : -0.05F), 0.0F, 1.0F);
        if (still > 0.0F) {
            for (int i = 0; i < COUNT; i++) {
                float held = i >= ELBOW && i != HIP && i != HIP + 1 && touch[i].y < 0.3F ? still * 0.35F : still;
                u.set(at[i]).sub(was[i]);
                at[i].lerp(before[i], held);
                was[i].set(at[i]).sub(u.mul(1.0F - held));
            }
        }
        for (int i = 0; i < 4; i++) {
            hinge(at, i, axes[i]);
        }
        age++;
    }

    private float fade(float span) {
        float left = age < span ? 1.0F - age / span : 0.0F;
        return left * left;
    }

    private void tense(float tone, float stand) {
        for (int s = 0; s < 2; s++) {
            int o = 1 - s;
            keep(HIP + s, FOOT + s, stand);
            keep(KNEE + s, CHEST, stand);
            keep(KNEE + s, SPINE, stand);
            keep(KNEE + s, HIP + o, stand * 0.6F);
            keep(FOOT + s, SPINE, stand * 0.6F);
            keep(ARM + s, HAND + s, tone);
            keep(ELBOW + s, SPINE, tone);
            keep(ELBOW + s, ARM + o, tone);
            keep(ELBOW + s, HEAD, tone * 0.5F);
            keep(HAND + s, SPINE, tone * 0.5F);
            keep(HEAD, ARM + s, tone);
            keep(HIP + s, ARM + s, tone);
            keep(HIP + s, ARM + o, tone);
        }
        keep(HEAD, SPINE, tone);
        keep(PELVIS, CHEST, tone);
    }

    private void keep(int a, int b, float firm) {
        reach(a, b, goal[a].distance(goal[b]), firm, 0.0F);
    }

    private void pull(Rod rod, float begun) {
        float length = at[rod.a].distance(at[rod.b]);
        float want = Ease.clamp(length, Ease.lerp(settled, Math.min(begun, rod.shortest), rod.shortest),
                begun > rod.longest ? Ease.lerp(settled, begun, rod.longest) : rod.longest);
        if (want != length) {
            reach(rod.a, rod.b, want, rod.firm, rod.firm < 1.0F ? DULL : 0.0F);
        }
    }

    private void reach(int a, int b, float want, float firm, float dull) {
        u.set(at[b]).sub(at[a]);
        float length = Math.max(1.0E-5F, u.length());
        u.mul((length - want) / length * firm / (LIGHT[a] + LIGHT[b]));
        nudge(a, u, LIGHT[a], dull);
        nudge(b, u, -LIGHT[b], dull);
    }

    private void nudge(int i, Vector3f by, float share, float dull) {
        at[i].add(by.x * share, by.y * share, by.z * share);
        if (dull > 0.0F) {
            share *= dull;
            was[i].add(by.x * share, by.y * share, by.z * share);
        }
    }

    private void hinges() {
        lean(at, 0, frame);
        for (int s = 0; s < 2; s++) {
            Vector3f hip = at[HIP + s];
            Vector3f knee = at[KNEE + s];
            Vector3f foot = at[FOOT + s];
            frame.getColumn(0, n);
            u.set(foot).sub(hip);
            v.set(n).cross(u).normalize();
            w.set(knee).sub(hip);
            float ahead = w.dot(v);
            float least = 0.02F * actor.legs[0].reach * actor.unit();
            if (ahead < least) {
                v.mul(Math.min(SLOW, least - ahead) * strict);
                nudge(KNEE + s, v, 0.5F, DULL);
                nudge(FOOT + s, v, -0.3F, DULL);
                nudge(HIP + s, v, -0.2F, DULL);
            }
            w.set(knee).sub(hip);
            float aside = w.dot(n) * (s == 0 ? -1.0F : 1.0F);
            float most = 0.62F * w.length();
            float inner = -0.2F * w.length();
            float over = aside > most ? aside - most : aside < inner ? aside - inner : 0.0F;
            if (over != 0.0F) {
                bend(SPINE, HIP + s, KNEE + s, v.set(n).mul(-over * 0.3F * (s == 0 ? -1.0F : 1.0F)));
            }
            frame.getColumn(2, v);
            float behind = w.dot(v);
            float limit = 0.34F * w.length();
            if (behind > limit) {
                bend(SPINE, HIP + s, KNEE + s, v.mul((limit - behind) * 0.4F));
            }
        }
    }

    private void bend(int a, int b, int c, Vector3f by) {
        float length = by.length();
        by.mul(Math.min(1.0F, SLOW / Math.max(1.0E-6F, length)) * strict);
        nudge(c, by, 0.5F, DULL);
        nudge(a, by, 0.3F, DULL);
        nudge(b, by, -0.8F, DULL);
    }

    private void hinge(Vector3f[] p, int limb, Vector3f axis) {
        int from = limb < 2 ? ARM + limb : HIP + limb - 2;
        int mid = limb < 2 ? ELBOW + limb : KNEE + limb - 2;
        int to = limb < 2 ? HAND + limb : FOOT + limb - 2;
        u.set(p[mid]).sub(p[from]).normalize();
        v.set(p[to]).sub(p[mid]).normalize();
        w.set(v).cross(u);
        float bend = w.length();
        if (w.dot(axis) < 0.0F) {
            w.negate();
        }
        if (bend > 1.0E-4F) {
            w.div(bend);
        }
        float trust = Ease.ramp(bend, 0.1F, 0.4F) * 0.5F;
        axis.lerp(w, trust);
        u.add(v).normalize();
        axis.sub(v.set(u).mul(axis.dot(u))).normalize();
    }

    private void rub(int i) {
        if (touch[i].lengthSquared() < 0.1F) {
            return;
        }
        n.set(touch[i]).normalize();
        u.set(at[i]).sub(was[i]);
        v.set(n).mul(u.dot(n));
        u.sub(v).mul(n.y < 0.5F ? 0.1F : i == HAND || i == HAND + 1 ? 0.3F : 0.42F);
        was[i].add(u).add(v.mul(0.9F));
    }

    private void out(int i) {
        Vector3f p = at[i];
        float wide = Math.max(back[i], front[i]);
        for (int b = 0; b < boxes.length; b += 6) {
            if (p.x + wide <= boxes[b] || p.x - wide >= boxes[b + 3] || p.y + wide <= boxes[b + 1] || p.y - wide >= boxes[b + 4]
                    || p.z + wide <= boxes[b + 2] || p.z - wide >= boxes[b + 5]) {
                continue;
            }
            u.set(Ease.clamp(p.x, boxes[b], boxes[b + 3]), Ease.clamp(p.y, boxes[b + 1], boxes[b + 4]), Ease.clamp(p.z, boxes[b + 2], boxes[b + 5]));
            n.set(p).sub(u);
            float far = n.length();
            float deep;
            if (far > 1.0E-4F) {
                n.div(far);
                deep = thick(i) - far;
            } else {
                deep = inside(p, b, n) + thick(i);
            }
            if (deep <= 0.0F) {
                continue;
            }
            p.add(u.set(n).mul(deep));
            touch[i].add(n);
        }
    }

    private float inside(Vector3f p, int b, Vector3f way) {
        float best = boxes[b + 4] - p.y;
        way.set(0.0F, 1.0F, 0.0F);
        float[] sides = {p.x - boxes[b], boxes[b + 3] - p.x, p.z - boxes[b + 2], boxes[b + 5] - p.z};
        for (int k = 0; k < 4; k++) {
            if (sides[k] < best * 0.8F) {
                best = sides[k];
                way.set(k == 0 ? -1.0F : k == 1 ? 1.0F : 0.0F, 0.0F, k == 2 ? -1.0F : k == 3 ? 1.0F : 0.0F);
            }
        }
        return best;
    }

    private float thick(int i) {
        if (back[i] == front[i]) {
            return back[i];
        }
        lean(at, i == PELVIS || i == HIP || i == HIP + 1 ? 0 : i == SPINE ? 1 : 2, frame);
        frame.getColumn(2, w);
        float face = -w.dot(n);
        return 0.5F * (back[i] + front[i]) + 0.5F * (back[i] - front[i]) * face;
    }

    private void shun(int i, Vector3f guard, float wide, float high) {
        Vector3f p = at[i];
        if (p.y > guard.y + high) {
            return;
        }
        float dx = p.x - guard.x;
        float dz = p.z - guard.z;
        float far = (float) Math.sqrt(dx * dx + dz * dz);
        float least = wide + back[i];
        if (far < least && far > 1.0E-3F) {
            float by = (least - far) * 0.3F / far;
            p.add(dx * by, 0.0F, dz * by);
            was[i].add(dx * by * 0.9F, 0.0F, dz * by * 0.9F);
        }
    }

    void draw(float partial) {
        Pose pose = actor.pose;
        Vector3f[] p = points();
        for (int i = 0; i < COUNT; i++) {
            home.transformPosition(p[i].set(before[i]).lerp(at[i], partial)).div(actor.unit());
        }
        int[] trunk = {actor.hips, actor.waist, actor.chest, actor.neck, actor.head};
        for (int bone = 0; bone < actor.bones.size; bone++) {
            pose.place(bone);
            for (int i = 0; i < 5; i++) {
                if (trunk[i] != bone) {
                    continue;
                }
                Matrix4f matrix = pose.world(bone);
                lean(p, i, frame);
                Quaternionf turn = frame.getNormalizedRotation(new Quaternionf()).mul(rest[i]);
                if (i == 0) {
                    matrix.translationRotate(p[PELVIS].x, p[PELVIS].y, p[PELVIS].z, turn);
                } else {
                    matrix.translationRotate(matrix.m30(), matrix.m31(), matrix.m32(), turn);
                }
            }
        }
        for (int i = 0; i < 4; i++) {
            Limb limb = i < 2 ? actor.arms[i] : actor.legs[i - 2];
            Vector3f axis = home.transformDirection(new Vector3f(axesBefore[i]).lerp(axes[i], partial)).normalize();
            int from = i < 2 ? ARM + i : HIP + i - 2;
            limb.trace(pose, p[from], p[from + 2], p[from + 4], axis);
        }
    }

    Vector3f where(int part, float partial, Vector3f into) {
        return into.set(before[part]).lerp(at[part], partial);
    }
}
