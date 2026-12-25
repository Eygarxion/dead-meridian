package com.eygarxion.deadmeridian.client.rig;

import java.util.Arrays;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Two bones that can be made to reach for a point: a leg for the ground, an arm for a wall or a throat. A leg gives back the resting pose exactly when its foot is at home. */
public final class Limb {
    public final int upper;
    public final int lower;
    public final int end;
    /** Where the ankle or wrist rests, in model space. */
    public final Vector3f home;
    final float reach;
    /** Height of the hip over the ankle at rest. */
    final float tall;
    final boolean knee;
    private final int root;
    private final float upperLength;
    private final float lowerLength;
    private final Matrix3f upperFrame = new Matrix3f();
    private final Matrix3f lowerFrame = new Matrix3f();
    private final Vector3f bend = new Vector3f();
    private final Quaternionf endRest = new Quaternionf();
    private final int[] followers;

    private final Vector3f from = new Vector3f();
    private final Vector3f line = new Vector3f();
    private final Vector3f out = new Vector3f();
    private final Vector3f hinge = new Vector3f();
    private final Vector3f joint = new Vector3f();
    private final Vector3f tip = new Vector3f();
    private final Matrix3f frame = new Matrix3f();
    private final Matrix3f turned = new Matrix3f();
    private final Quaternionf wanted = new Quaternionf();
    private final Quaternionf own = new Quaternionf();

    Limb(Skeleton rig, String upper, String lower, String end, boolean knee) {
        this.knee = knee;
        this.upper = rig.find(upper);
        this.lower = rig.find(lower);
        this.end = rig.find(end);
        root = rig.parents[this.upper];
        Vector3f hip = rig.restWorld(this.upper).getTranslation(new Vector3f());
        Vector3f mid = rig.restWorld(this.lower).getTranslation(new Vector3f());
        home = rig.restWorld(this.end).getTranslation(new Vector3f());
        upperLength = mid.distance(hip);
        lowerLength = home.distance(mid);
        reach = upperLength + lowerLength;
        tall = hip.y - home.y;
        line.set(home).sub(hip).normalize();
        out.set(mid).sub(hip);
        out.sub(new Vector3f(line).mul(out.dot(line)));
        if (out.length() < reach * 0.02F) {
            out.set(0.0F, 0.0F, knee ? -1.0F : 1.0F);
            out.sub(new Vector3f(line).mul(out.dot(line)));
        }
        out.normalize();
        hinge.set(line).cross(out).normalize();
        Matrix3f back = new Matrix3f(rig.restWorld(root)).invert();
        back.transform(out, bend);
        inverseFrame(rig.restWorld(this.upper), new Vector3f(mid).sub(hip), upperFrame);
        inverseFrame(rig.restWorld(this.lower), new Vector3f(home).sub(mid), lowerFrame);
        rig.restWorld(this.end).getNormalizedRotation(endRest);
        int count = 0;
        int[] found = new int[rig.size];
        for (int i = this.upper + 1; i < rig.size; i++) {
            if (i != this.lower && i != this.end && rig.under(i, this.upper)) {
                found[count++] = i;
            }
        }
        followers = Arrays.copyOf(found, count);
    }

    private void inverseFrame(Matrix4f bone, Vector3f along, Matrix3f into) {
        Matrix3f local = new Matrix3f(bone).invert();
        Vector3f a = local.transform(along, new Vector3f());
        Vector3f w = local.transform(hinge, new Vector3f());
        frame(a, w, into);
        into.transpose();
    }

    private static void frame(Vector3f along, Vector3f hinge, Matrix3f into) {
        float length = 1.0F / along.length();
        float ax = along.x * length;
        float ay = along.y * length;
        float az = along.z * length;
        float dot = hinge.x * ax + hinge.y * ay + hinge.z * az;
        float hx = hinge.x - ax * dot;
        float hy = hinge.y - ay * dot;
        float hz = hinge.z - az * dot;
        float size = 1.0F / (float) Math.sqrt(hx * hx + hy * hy + hz * hz);
        hx *= size;
        hy *= size;
        hz *= size;
        into.set(ax, ay, az, hx, hy, hz, ay * hz - az * hy, az * hx - ax * hz, ax * hy - ay * hx);
    }

    /** How far the hips have to come down before this limb can touch the point, zero when it already does. */
    float shortfall(Pose pose, float x, float y, float z) {
        hip(pose, from);
        float flat = (from.x - x) * (from.x - x) + (from.z - z) * (from.z - z);
        float length = reach * 0.98F;
        float under = length * length - flat;
        return from.y - (y + (float) Math.sqrt(Math.max(under, length * length * 0.09F)));
    }

    /** How far the hips sink while a foot is this far in front of them or behind them. */
    float dip(float flat) {
        float length = reach * 0.98F;
        return Math.max(0.0F, tall - (float) Math.sqrt(Math.max(length * length - flat * flat, length * length * 0.16F)));
    }

    private void hip(Pose pose, Vector3f into) {
        int k = upper * 3;
        into.set(pose.rig.pivots[k] + pose.shift[k], pose.rig.pivots[k + 1] + pose.shift[k + 1], pose.rig.pivots[k + 2] + pose.shift[k + 2]);
        pose.world(root).transformPosition(into);
    }

    /**
     * Puts the end of the limb on the point. {@code turn} is applied on top of the way the foot or hand rests in the world, without
     * it the hand just follows the forearm. A weight below one mixes with the pose the bones already have.
     */
    void solve(Pose pose, float x, float y, float z, Quaternionf turn, float weight) {
        if (weight <= 0.0F) {
            return;
        }
        hip(pose, from);
        line.set(x, y, z).sub(from);
        float distance = Math.max(line.length(), 0.001F);
        line.div(distance);
        float full = reach * 0.998F;
        float ease = reach * 0.97F;
        float length = distance > ease ? ease + (full - ease) * (1.0F - (float) Math.exp(-(distance - ease) / (full - ease))) : distance;
        length = Math.max(length, Math.abs(upperLength - lowerLength) * 1.02F + 0.05F);
        if (knee) {
            pose.world(root).transformDirection(bend, out);
        } else {
            elbow(pose.world(root));
        }
        out.sub(line.x * out.dot(line), line.y * out.dot(line), line.z * out.dot(line));
        if (out.lengthSquared() < 1.0E-4F) {
            out.set(0.0F, 0.0F, -1.0F).sub(line.x * -line.z, line.y * -line.z, line.z * -line.z);
        }
        out.normalize();
        float cos = (upperLength * upperLength + length * length - lowerLength * lowerLength) / (2.0F * upperLength * length);
        cos = Math.min(1.0F, Math.max(-1.0F, cos));
        float sin = (float) Math.sqrt(1.0F - cos * cos);
        joint.set(line).mul(upperLength * cos).add(out.x * upperLength * sin, out.y * upperLength * sin, out.z * upperLength * sin);
        tip.set(line).mul(length).sub(joint);
        hinge.set(line).cross(out).normalize();
        frame(joint, hinge, frame);
        frame.mul(upperFrame, turned);
        place(pose, upper, turned.getNormalizedRotation(wanted), weight);
        frame(tip, hinge, frame);
        frame.mul(lowerFrame, turned);
        place(pose, lower, turned.getNormalizedRotation(wanted), weight);
        if (turn == null) {
            pose.place(end);
        } else {
            place(pose, end, wanted.set(turn).mul(endRest), weight);
        }
        for (int follower : followers) {
            pose.place(follower);
        }
    }

    /** An elbow points back while the arm hangs, down when it reaches ahead and to the front when it is raised, and always a little out. */
    private void elbow(Matrix4f chest) {
        float x = chest.m00() * line.x + chest.m01() * line.y + chest.m02() * line.z;
        float y = chest.m10() * line.x + chest.m11() * line.y + chest.m12() * line.z;
        float z = chest.m20() * line.x + chest.m21() * line.y + chest.m22() * line.z;
        out.set(0.55F * Math.signum(home.x) - x * 0.2F, z - 0.35F * Math.abs(x), -y);
        chest.transformDirection(out);
    }

    private void place(Pose pose, int bone, Quaternionf rotation, float weight) {
        pose.place(bone);
        Matrix4f matrix = pose.world(bone);
        if (weight < 1.0F) {
            rotation.set(matrix.getNormalizedRotation(own).slerp(rotation, weight));
        }
        matrix.translationRotate(matrix.m30(), matrix.m31(), matrix.m32(), rotation);
    }
}
