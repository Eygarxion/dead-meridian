package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** Sneaks around its prey, goes up the nearest wall and drops from there. */
public final class ProwlerRig extends Climber {
    private static final int STALK = 1;
    private static final int LEAP = 3;
    private static final int LOW = 0;

    private final int hood = bone("hood");

    ProwlerRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 1.0F);
        stride.ground(20.0F, 38.0F).speed(0.12F, 0.34F).grip(0.6F, 0.34F).lift(1.8F, 4.6F).ankle(36.0F, 8.0F).settle(6.0F);
        sway = 0.7F;
        armSwing = 20.0F;
        runLean = 18.0F;
        runArm = 30.0F;
        runFore = 14.0F;
        flinch = 6.0F;
        wall = 8.0F;
        round = 15.0F;
        handHigh = 23.5F;
        handWide = 5.5F;
        footHigh = 5.5F;
        footWide = 5.0F;
        along = new float[]{-15.0F, -9.0F, -8.0F, 0.0F, 4.0F};
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int phase = cue.dead ? 0 : cue.action;
        motion.act(phase, "", "", "crouch", "leap", "land");
        motion.hold("dive", phase == LEAP && motion.rising() < -0.02F);
        motion.hold("shy", !cue.dead && cue.shy && phase != LEAP);
        motion.hold("death", cue.dead);
        motion.ease(LOW, phase == STALK && !cue.flag ? 1.0F : 0.0F, 0.1F, 0.2F);
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        super.live(motion, cue, partial, time);
        float low = Ease.smooth(motion.extra(LOW, partial)) * (1.0F - 0.6F * motion.running(partial));
        pose.shift(hips, 0.0F, -1.5F * low, 0.0F);
        pose.turn(waist, 5.0F * low, 0.0F, 0.0F);
        pose.turn(chest, 7.0F * low, 0.0F, 0.0F);
        pose.turn(head, -12.0F * low, 0.0F, 0.0F);
        both(arm, -12.0F * low, 0.0F, 3.0F * low);
        both(fore, -26.0F * low, 0.0F, 0.0F);
        both(hand, 26.0F * low, 0.0F, 0.0F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float coil = motion.weight("crouch", partial) * Ease.ramp(motion.time("crouch", partial), 4.0F, 10.0F);
        if (coil > 0.0F) {
            // weighs the jump, the way a cat does
            pose.turn(hips, 0.0F, 2.6F * sin(time * 9.0F) * coil, 2.0F * sin(time * 9.0F) * coil);
            pose.turn(chest, 0.6F * sin(time * 31.0F) * coil, -2.0F * sin(time * 9.0F) * coil, 0.0F);
        }
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        pose.turn(hood, Ease.clamp(ahead * 0.12F, -2.0F, 2.0F), 0.0F, 0.0F);
        // in the air the body follows its own path
        float flying = Math.max(motion.weight("leap", partial), motion.weight("dive", partial)) * motion.air(partial);
        if (flying > 0.0F) {
            float path = (float) Math.toDegrees(Math.atan2(-motion.rising(), Math.max(0.12F, motion.speed(partial))));
            pose.turn(root, Ease.clamp(path * 0.45F, -28.0F, 34.0F) * flying, 0.0F, 0.0F);
        }
    }
}
