package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;
import org.joml.Quaternionf;

/** A biped that goes up walls. Each hand and foot takes hold of a spot and keeps it until the body has passed. */
public abstract class Climber extends Biped {
    private static final int CLIMB = 7;

    /** Distance from the middle of the body to the wall. */
    protected float wall = 8.0F;
    /** Height gained by one full round of all four limbs. */
    protected float round = 20.0F;
    protected float handHigh = 26.0F;
    protected float handWide = 6.0F;
    protected float footHigh = 5.0F;
    protected float footWide = 5.0F;
    /** Turns of hips, waist, chest, neck and head that bring the body along the wall. */
    protected float[] along = {-20.0F, -8.0F, -8.0F, 0.0F, 10.0F};
    private final Quaternionf sole = new Quaternionf();

    protected Climber(Skeleton bones, Map<String, Clip> clips, float scale) {
        super(bones, clips, scale);
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.ease(CLIMB, cue.flag && !cue.dead ? 1.0F : 0.0F, 0.25F, 0.2F);
    }

    protected final float climbing(Motion motion, float partial) {
        return Ease.smooth(motion.extra(CLIMB, partial));
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        super.live(motion, cue, partial, time);
        float up = climbing(motion, partial);
        if (up <= 0.0F) {
            return;
        }
        float beat = TURN * passed(cue);
        int[] spine = {hips, waist, chest, neck, head};
        for (int i = 0; i < 5; i++) {
            pose.hush(spine[i], 1.0F - up);
            pose.turn(spine[i], along[i] * up, 0.0F, 0.0F);
        }
        pose.turn(hips, 0.0F, 0.0F, 7.0F * sin(beat) * up);
        pose.turn(chest, 0.0F, 6.0F * sin(beat) * up, -10.0F * sin(beat) * up);
        pose.turn(head, 0.0F, -4.0F * sin(beat) * up, 6.0F * sin(beat) * up);
        pose.shift(hips, 1.0F * sin(beat) * up, 0.8F * cos(beat * 2.0F) * up, 0.0F);
    }

    private float passed(Cue cue) {
        return (float) (cue.drawnY * 16.0 / (scale * cue.size) / round % 1.0 + 1.0) % 1.0F;
    }

    @Override
    protected void place(Motion motion, Cue cue, float partial, float held) {
        super.place(motion, cue, partial, held);
        float up = climbing(motion, partial);
        if (up <= 0.0F) {
            return;
        }
        float passed = passed(cue);
        for (int s = 0; s < 2; s++) {
            hold(arms[s], passed + 0.5F * s, handHigh, SIDES[s] * handWide, null, up);
            hold(legs[s], passed + 0.5F + 0.5F * s, footHigh, SIDES[s] * footWide, sole.rotationX(1.25F), up);
        }
    }

    private void hold(Limb limb, float beat, float high, float wide, Quaternionf turn, float weight) {
        float at = Motion.fract(beat);
        float grip = 0.68F;
        float y;
        float off = 0.0F;
        if (at < grip) {
            y = 0.5F - at / grip;
        } else {
            float way = (at - grip) / (1.0F - grip);
            y = Ease.smooth(way) - 0.5F;
            off = (float) Math.sin(Math.PI * way);
        }
        float wrist = limb.knee ? legs[LEFT].home.y : 1.5F;
        limb.solve(pose, wide * (1.0F + 0.15F * off), high + y * grip * round, -wall + wrist + off * round * 0.16F, turn, weight);
    }
}
