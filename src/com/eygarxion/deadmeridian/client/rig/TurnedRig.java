package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** Was a player a moment ago. The body still knows how to walk, it only forgets what for. */
public final class TurnedRig extends Biped {
    private static final int HUNT = 0;
    private static final int JERK = 1;

    TurnedRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.9375F);
        stride.ground(16.0F, 30.0F).speed(0.07F, 0.24F).grip(0.66F, 0.42F).lift(1.2F, 3.4F).ankle(26.0F, 9.0F).settle(8.0F).drag(0.6F);
        limp = 0.7F;
        sway = 1.2F;
        hipRoll = 4.0F;
        chestRoll = 3.0F;
        armSwing = 9.0F;
        foreSwing = 7.0F;
        runArm = 7.0F;
        runFore = 6.0F;
        runLean = 13.0F;
        steady = 0.55F;
        loose = 0.7F;
        flinch = 7.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        boolean hunts = cue.angry && !cue.dead;
        if (hunts && motion.extra(HUNT, 1.0F) == 0.0F) {
            motion.stop("recall");
            motion.play("wake");
        }
        motion.ease(HUNT, hunts ? 1.0F : 0.0F, 0.12F, 0.05F);
        // now and then it finds its own hand and does not know it
        int beat = cue.age + (int) (motion.seed * 97.0F);
        if (!hunts && !cue.dead && motion.going(1.0F) < 0.05F && beat % 260 == 0) {
            motion.play("recall");
        }
        if (motion.going(1.0F) > 0.3F || cue.dead) {
            motion.stop("recall");
        }
        motion.ease(JERK, !cue.dead && (beat / 3) * 7919 % 41 < 2 ? 1.0F : 0.0F, 1.0F, 0.3F);
        motion.hold("death", cue.dead);
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        super.live(motion, cue, partial, time);
        // the head hangs to one side, the shoulder below it as well
        float side = motion.seed % 1.0F < 0.5F ? 1.0F : -1.0F;
        float hunt = Ease.smooth(motion.extra(HUNT, partial));
        float slack = 1.0F - 0.6F * hunt;
        pose.turn(head, 3.0F * sin(time * 0.7F) * slack, 5.0F * sin(time * 0.31F) * slack, side * (12.0F + 4.0F * sin(time * 0.53F)) * slack);
        pose.turn(neck, 4.0F * slack, 0.0F, side * 4.0F * slack);
        pose.turn(chest, 2.0F * slack, 0.0F, side * 3.0F * slack);
        if (hunt > 0.0F) {
            reach(time, hunt, motion.phase(partial) * motion.going(partial));
        }
    }

    /** Both hands go for the throat, never at the same height and never still. */
    private void reach(float time, float by, float step) {
        for (int s = 0; s < 2; s++) {
            float beat = time * 4.2F + s * 2.3F;
            float claw = sin(beat) + 0.5F * sin(beat * 1.9F);
            pose.turn(arm[s], (-80.0F - s * 9.0F + 4.0F * claw + 5.0F * sin(TURN * step + s * 3.0F)) * by, -SIDES[s] * (9.0F - 3.0F * claw) * by, SIDES[s] * 5.0F * by);
            pose.turn(fore[s], (-2.0F - 7.0F * claw + s * 6.0F) * by, 0.0F, 0.0F);
            pose.turn(hand[s], (-6.0F + 16.0F * sin(beat * 1.3F + 1.0F)) * by, 0.0F, SIDES[s] * 6.0F * claw * by);
            pose.turn(clav[s], 0.0F, -SIDES[s] * 9.0F * by, 0.0F);
        }
        pose.turn(chest, 5.0F * by, 0.0F, 0.0F);
        pose.turn(neck, 6.0F * by, 0.0F, 0.0F);
        pose.turn(head, -9.0F * by, 0.0F, 0.0F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float jerk = motion.extra(JERK, partial) * (1.0F - 0.5F * motion.running(partial));
        pose.turn(head, -4.0F * jerk, 13.0F * jerk, -9.0F * jerk);
        pose.turn(arm[RIGHT], -7.0F * jerk, 0.0F, 6.0F * jerk);
        pose.turn(fore[RIGHT], -12.0F * jerk, 0.0F, 0.0F);
    }
}
