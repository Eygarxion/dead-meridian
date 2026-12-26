package com.eygarxion.deadmeridian.client.rig;

import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

public final class Actor {
    interface Floor {
        float height(float x, float z);
    }

    record Grip(boolean victim, boolean own, boolean foot, int side, int bone, float right, float up, float ahead, float from, float to, float in,
            float out) {
        float weight(float time) {
            return Ease.window(time, from - in, from, to, to + out);
        }
    }

    static final int LEFT = 0;
    static final int RIGHT = 1;
    private static final float SKULL = 5.7F;
    private static final float TALL = 9.7F;

    public final Skeleton bones;
    public final Pose pose;
    public final float scale;
    final Matrix4f base = new Matrix4f();
    final Limb[] arms;
    final Limb[] legs;
    final int hips;
    final int waist;
    final int chest;
    final int neck;
    final int head;
    float crown = 1.0F;
    private final Clip clip;
    private final Clip.Hold hold = new Clip.Hold();
    private final float toe;
    private final float heel;
    private final Vector3f[] soles = {new Vector3f(), new Vector3f()};
    private final Quaternionf[] stances = {new Quaternionf(), new Quaternionf()};
    private final Vector3f spot = new Vector3f();
    private final Matrix4f back = new Matrix4f();

    Actor(Skeleton bones, Clip clip, float scale) {
        this.bones = bones;
        this.clip = clip;
        this.scale = scale;
        pose = new Pose(bones);
        arms = limbs("arm", "fore", "hand", false);
        legs = limbs("leg", "shin", "foot", true);
        hips = bones.find("hips");
        waist = bones.find("waist");
        chest = bones.find("chest");
        neck = bones.find("neck");
        head = bones.find("head");
        boolean ankle = legs.length > 0 && legs[0].home.y > 0.5F;
        toe = ankle ? legs[0].reach * 0.24F : 2.0F;
        heel = ankle ? legs[0].reach * 0.1F : 2.0F;
    }

    private Limb[] limbs(String upper, String lower, String end, boolean knee) {
        if (bones.find(upper + "_l") < 0 || bones.find(end + "_l") < 0) {
            return new Limb[0];
        }
        return new Limb[]{new Limb(bones, upper + "_l", lower + "_l", end + "_l", knee),
                new Limb(bones, upper + "_r", lower + "_r", end + "_r", knee)};
    }

    public Matrix4f base() {
        return base;
    }

    float unit() {
        return scale / 16.0F;
    }

    void act(float time, float life, float heave, Floor floor) {
        pose.reset();
        hold.open();
        clip.lay(pose, time, 1.0F, hold);
        pose.turn(chest, -1.1F * (float) Math.sin(life * 0.13F) - 1.7F * heave * (float) Math.sin(life * 0.33F),
                0.5F * (float) Math.sin(life * 0.07F), 0.0F);
        pose.turn(head, 0.8F * (float) Math.sin(life * 0.09F + 1.0F), 0.7F * (float) Math.sin(life * 0.06F), 0.0F);
        pose.build();
        if (legs.length == 0) {
            return;
        }
        float drop = 0.0F;
        for (int i = 0; i < 2; i++) {
            float lift = step(i, floor);
            float need = legs[i].shortfall(pose, soles[i].x, soles[i].y, soles[i].z);
            float soft = legs[i].reach * 0.05F;
            need = need > soft ? need : need > -soft ? (need + soft) * (need + soft) / (4.0F * soft) : 0.0F;
            drop = Math.max(drop, need * hold.plant[i] * (1.0F - Ease.ramp(lift, 0.5F, 3.5F)));
        }
        if (drop > 0.0F) {
            pose.shift(hips, 0.0F, -Math.min(drop, legs[0].reach * 0.6F), 0.0F);
            pose.build();
        }
        for (int i = 0; i < 2; i++) {
            tread(i, hold.plant[i]);
        }
    }

    private float step(int side, Floor floor) {
        Limb leg = legs[side];
        int k = (side + 2) * 3;
        float pitch = (float) Math.toRadians(pose.turn[leg.end * 3]);
        float yaw = (float) Math.toRadians(-pose.turn[leg.end * 3 + 1]);
        float roll = (float) Math.toRadians(pose.turn[leg.end * 3 + 2]);
        float arm = pitch > 0.0F ? toe : -heel;
        float lift = hold.reach[k + 1];
        float rise = leg.home.y * ((float) Math.cos(pitch) - 1.0F) + arm * (float) Math.sin(pitch);
        float behind = -leg.home.y * (float) Math.sin(pitch) + arm * ((float) Math.cos(pitch) - 1.0F);
        Vector3f sole = soles[side];
        sole.set(leg.home.x + hold.reach[k], 0.0F, leg.home.z + hold.reach[k + 2]);
        base.transformPosition(spot.set(sole).mul(unit()));
        float ground = floor == null ? 0.0F : (floor.height(spot.x, spot.z) - base.m31()) / unit();
        sole.y = leg.home.y + lift + rise + ground;
        sole.x += (float) Math.sin(yaw) * behind;
        sole.z += (float) Math.cos(yaw) * behind;
        stances[side].rotationY(yaw).rotateX(-pitch).rotateZ(roll);
        return lift;
    }

    private void tread(int side, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        Limb leg = legs[side];
        Vector3f sole = soles[side];
        if (leg.home.y > 0.5F) {
            leg.solve(pose, sole.x, sole.y, sole.z, stances[side], weight);
            return;
        }
        leg.solve(pose, sole.x, sole.y, sole.z, null, weight);
        Matrix4f shin = pose.world(leg.lower);
        float upright = Math.min(1.0F, Math.abs(shin.m11()));
        float edge = toe * (float) Math.sqrt(1.0F - upright * upright);
        leg.solve(pose, sole.x, sole.y + edge, sole.z, null, weight);
    }

    void clear() {
        if (head < 0) {
            return;
        }
        Vector3f shoulder = new Vector3f();
        Vector3f worst = new Vector3f();
        Vector3f moved = new Vector3f();
        for (Limb arm : arms) {
            float side = Math.signum(arm.home.x);
            for (int turn = 0; turn < 3; turn++) {
                Matrix4f skull = pose.world(head);
                skull.invertAffine(back);
                Vector3f top = pose.world(arm.upper).getTranslation(shoulder);
                float most = 0.0F;
                float push = 0.0F;
                for (int i = 0; i < 7; i++) {
                    Matrix4f start = pose.world(i < 3 ? arm.upper : arm.lower);
                    Matrix4f stop = pose.world(i < 3 ? arm.lower : arm.end);
                    float part = i < 3 ? 0.5F + i * 0.25F : (i - 2) * 0.25F;
                    moved.set(start.m30(), start.m31(), start.m32()).lerp(spot.set(stop.m30(), stop.m31(), stop.m32()), part);
                    back.transformPosition(moved, spot);
                    float deep = Math.min(Math.min(SKULL - Math.abs(spot.x), SKULL - Math.abs(spot.z)), Math.min(spot.y + 1.0F, TALL - spot.y));
                    if (deep > most) {
                        most = deep;
                        push = SKULL - side * spot.x;
                        worst.set(moved);
                    }
                }
                if (most < 0.05F) {
                    break;
                }
                push *= side * Ease.ramp(most, 0.0F, 1.6F);
                worst.sub(top);
                moved.set(worst).add(skull.m00() * push, skull.m01() * push, skull.m02() * push);
                pose.face(arm.upper, new Quaternionf().rotationTo(worst, moved).mul(pose.world(arm.upper).getNormalizedRotation(new Quaternionf())),
                        1.0F);
                for (int i = arm.upper + 1; i < bones.size; i++) {
                    if (bones.under(i, arm.upper)) {
                        pose.place(i);
                    }
                }
            }
        }
    }

    void grip(Grip grip, Actor other, float time, float lower) {
        float weight = grip.weight(time);
        Limb[] limbs = grip.foot ? legs : arms;
        if (weight <= 0.0F || limbs.length == 0) {
            return;
        }
        other.point(grip.bone, grip.right, grip.up - lower, grip.ahead, spot);
        base.invertAffine(back).transformPosition(spot).div(unit());
        limbs[grip.side].solve(pose, spot.x, spot.y, spot.z, null, weight);
    }

    void gaze(Vector3f at) {
        if (hold.gaze <= 0.0F || head < 0) {
            return;
        }
        base.invertAffine(back).transformPosition(spot.set(at)).div(unit());
        turn(neck, spot, hold.gaze * 0.45F);
        turn(head, spot, hold.gaze);
    }

    private void turn(int bone, Vector3f at, float weight) {
        if (bone < 0) {
            return;
        }
        pose.place(bone);
        Matrix4f now = pose.world(bone);
        Matrix4f body = pose.world(chest);
        Vector3f way = new Vector3f(at).sub(now.m30(), now.m31() + 4.0F, now.m32());
        if (way.lengthSquared() < 1.0F) {
            return;
        }
        way.normalize();
        float x = way.dot(body.m00(), body.m01(), body.m02());
        float y = way.dot(body.m10(), body.m11(), body.m12());
        float z = way.dot(body.m20(), body.m21(), body.m22());
        float yaw = Ease.clamp((float) Math.atan2(x, -z), -1.25F, 1.25F);
        float pitch = Ease.clamp((float) Math.asin(Ease.clamp(y, -1.0F, 1.0F)), -1.15F, 0.9F);
        Quaternionf goal = body.getNormalizedRotation(new Quaternionf()).rotateY(-yaw).rotateX(pitch);
        pose.face(bone, goal, weight);
        for (int i = bone + 1; i < bones.size; i++) {
            if (i != head && bones.under(i, bone)) {
                pose.place(i);
            }
        }
    }

    public Vector3f head(float right, float up, float ahead, Vector3f into) {
        return point(head, right, up, ahead, into);
    }

    public Vector3f middle(Vector3f into) {
        return point(chest, 0.0F, hips < 0 ? 0.0F : 1.0F, 0.0F, into);
    }

    public Vector3f facing(Vector3f into) {
        pose.world(chest).transformDirection(into.set(0.0F, 0.0F, -1.0F));
        return base.transformDirection(into);
    }

    Vector3f point(int bone, float right, float up, float ahead, Vector3f into) {
        pose.world(bone).transformPosition(into.set(right, up, -ahead)).mul(unit());
        return base.transformPosition(into);
    }
}
