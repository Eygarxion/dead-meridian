package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;
import org.joml.Quaternionf;

/**
 * Moves one kind of mob. A rig is shared by all mobs of its kind, everything that belongs to a single one is in its {@link Motion}.
 * A frame is laid down in this order: breath and walk, the clips that are running, the look, loose parts, and at last the feet.
 */
public abstract class Rig {
    protected static final float TURN = (float) (2.0 * Math.PI);
    private static final Limb[] NO_LEGS = {};

    public final Skeleton bones;
    public final Pose pose;
    /** Blocks per 16 model units. */
    public final float scale;
    protected final Stride stride = new Stride();
    protected Limb[] legs = NO_LEGS;
    private final Map<String, Clip> clips;
    private final Footing[] footing = {new Footing(), new Footing(), new Footing(), new Footing()};
    protected final Clip.Hold hold = new Clip.Hold();
    private final Quaternionf turn = new Quaternionf();

    protected Rig(Skeleton bones, Map<String, Clip> clips, float scale) {
        this.bones = bones;
        this.clips = clips;
        this.scale = scale;
        pose = new Pose(bones);
    }

    protected final int bone(String name) {
        return bones.find(name);
    }

    public final Motion motion(int id) {
        return new Motion(id, legs, clips);
    }

    public final void tick(Motion motion, Cue cue, Motion.Ground ground) {
        motion.begin();
        act(motion, cue);
        motion.step(stride, scale * cue.size, cue.x, cue.y, cue.z, cue.yaw, cue.ground, cue.tipped > 0.5F, ground);
    }

    /** Once a tick: starts and stops clips. */
    protected abstract void act(Motion motion, Cue cue);

    /** Breath, walk and everything else a clip may take over. {@code time} is in seconds. */
    protected abstract void live(Motion motion, Cue cue, float partial, float time);

    /** What goes on top of the clips. */
    protected abstract void finish(Motion motion, Cue cue, float partial, float time);

    /** Brightness of the glowing parts, 1 as painted. Above that they are drawn a second time on top. */
    public float glow(Motion motion, Cue cue, float partial, float time) {
        return 1.0F;
    }

    public final void frame(Motion motion, Cue cue, float partial) {
        pose.reset();
        float time = motion.seed + (cue.age + partial) / 20.0F;
        live(motion, cue, partial, time);
        hold.reset((1.0F - motion.air(partial)) * (1.0F - cue.tipped));
        motion.runs.forEach((name, run) -> {
            float weight = Ease.lerp(partial, run.weightO, run.weight);
            if (weight > 0.0F) {
                run.clip.lay(pose, Ease.lerp(partial, run.timeO, run.time), weight, hold);
            }
        });
        finish(motion, cue, partial, time);
        for (int i = 0; i < legs.length; i++) {
            // on a held foot a shift moves the place it stands on
            if (legs[i].knee) {
                pose.takeShift(legs[i].end, footing[i]);
            }
        }
        stand(motion, cue, partial, hold.feet);
        pose.build();
        place(motion, cue, partial, hold.feet);
    }

    /** Brings the hips down as far as the feet need it. Runs before the bones are built. */
    protected void stand(Motion motion, Cue cue, float partial, float held) {
        if (legs.length == 0) {
            return;
        }
        int hips = bones.parents[legs[0].upper];
        pose.shift(hips, 0.0F, motion.sink(partial) * held, 0.0F);
        for (int bone = 0; bone <= hips; bone++) {
            pose.place(bone);
        }
        float drop = 0.0F;
        for (int i = 0; i < legs.length && legs[i].knee; i++) {
            Footing foot = foot(motion, cue, i, partial);
            float need = legs[i].shortfall(pose, foot.x, foot.y, foot.z);
            float soft = legs[i].reach * 0.07F;
            // starts to give a little before the leg is straight, so that the knee never snaps
            need = need > soft ? need : need > -soft ? (need + soft) * (need + soft) / (4.0F * soft) : 0.0F;
            drop = Math.max(drop, need * foot.weight * held);
        }
        pose.shift(hips, 0.0F, -Math.min(drop, legs[0].reach * 0.45F), 0.0F);
    }

    /** Puts the limbs where they belong once the body is built. */
    protected void place(Motion motion, Cue cue, float partial, float held) {
        for (int i = 0; i < legs.length; i++) {
            float weight = held * bears(i, motion, partial);
            if (weight > 0.0F) {
                Footing foot = foot(motion, cue, i, partial);
                turn.rotationY((float) Math.toRadians(-foot.yaw)).rotateX((float) Math.toRadians(-foot.pitch));
                legs[i].solve(pose, foot.x, foot.y, foot.z, legs[i].knee ? turn : palm(foot), weight);
            }
        }
    }

    /** How a hand is laid on the ground, or null to let it follow the forearm. */
    protected Quaternionf palm(Footing hand) {
        return null;
    }

    /** How much of the walk a limb takes part in. Hands only do on a mob that runs on all fours. */
    protected float bears(int limb, Motion motion, float partial) {
        return 1.0F;
    }

    /** Where a foot is in this frame, in model space. */
    static final class Footing {
        float x;
        float y;
        float z;
        float yaw;
        float pitch;
        float weight;
        /** 0 on the ground, 1 in the middle of a step. */
        float lifted;
        float stepX;
        float stepY;
        float stepZ;
    }

    private Footing foot(Motion motion, Cue cue, int index, float partial) {
        Motion.Foot foot = motion.feet[index];
        Limb leg = legs[index];
        Footing out = footing[index];
        double wx = foot.x;
        double wy = foot.y;
        double wz = foot.z;
        float yaw = foot.yaw;
        float running = motion.running(partial);
        float going = motion.going(partial);
        float grip = motion.grip(partial);
        float toes = stride.toes * going * (1.0F - 0.75F * running);
        out.weight = 1.0F;
        out.lifted = 0.0F;
        if (foot.swing != Motion.PLANTED) {
            float swing = Ease.clamp(Ease.lerp(partial, foot.swingO, foot.swing), 0.0F, 1.0F);
            // a running foot is snatched off the ground, or the body would leave it behind
            float snatch = 0.75F * running;
            float way = swing * swing * (3.0F - 2.0F * swing) + snatch * swing * (1.0F - swing) * (1.0F - swing);
            double tx = foot.txO + (foot.tx - foot.txO) * partial;
            double ty = foot.tyO + (foot.ty - foot.tyO) * partial;
            double tz = foot.tzO + (foot.tz - foot.tzO) * partial;
            wx += (tx - wx) * way;
            wz += (tz - wz) * way;
            // up early, down late, so that the toes clear the edge of a step
            wy += (ty - wy) * (ty > wy ? Ease.ramp(swing, 0.0F, 0.55F) : Ease.ramp(swing, 0.45F, 1.0F));
            wy += foot.height * scale * cue.size / 16.0F * Math.pow(Math.sin(Math.PI * Math.pow(swing, 0.85)), 1.2);
            yaw += Motion.wrap(foot.tyaw - yaw) * way;
            out.lifted = (float) Math.sin(Math.PI * swing);
            out.pitch = !leg.knee ? 0.0F : foot.roll * (1.0F - Ease.ramp(swing, 0.0F, 0.55F)) - toes * Ease.ramp(swing, 0.5F, 0.95F);
            out.weight = Math.max(Ease.ramp(swing, 0.45F, 1.0F), 1.0F - Ease.ramp(swing, 0.0F, 0.5F));
        } else {
            float local = motion.local(stride, index, partial) / grip;
            out.pitch = !leg.knee || local > 1.0F ? 0.0F
                    : going * stride.roll * Ease.ramp(local, 0.6F, 1.0F) - toes * (1.0F - Ease.ramp(local, 0.0F, 0.22F));
        }
        double angle = Math.toRadians(180.0F - cue.drawnYaw);
        double sin = Math.sin(angle);
        double cos = Math.cos(angle);
        double units = 16.0 / (scale * cue.size);
        double dx = (wx - cue.drawnX) * units;
        double dz = (wz - cue.drawnZ) * units;
        out.x = (float) (cos * dx - sin * dz);
        out.z = (float) (sin * dx + cos * dz);
        out.y = (float) ((wy - cue.drawnY) * units) + leg.home.y;
        out.yaw = Motion.wrap(yaw - cue.drawnYaw);
        // the foot rolls over its toes when it goes up and over its heel when it comes down
        float pitch = (float) Math.toRadians(out.pitch);
        float arm = out.pitch > 0.0F ? toe(index) : -heel(index);
        float rise = (float) (leg.home.y * (Math.cos(pitch) - 1.0) + arm * Math.sin(pitch));
        float back = (float) (-leg.home.y * Math.sin(pitch) + arm * (Math.cos(pitch) - 1.0));
        double way = Math.toRadians(-out.yaw);
        out.x += (float) Math.sin(way) * back;
        out.y += rise;
        out.z += (float) Math.cos(way) * back;
        out.pitch += pose.footPitch(leg.end);
        out.x += out.stepX;
        out.y += out.stepY;
        out.z += out.stepZ;
        return out;
    }

    /** How far the ball of the foot is in front of the ankle, and the heel behind it. */
    protected float toe(int leg) {
        return legs[leg].reach * 0.24F;
    }

    protected float heel(int leg) {
        return legs[leg].reach * 0.1F;
    }
}
