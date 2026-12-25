package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** The common dead. They all have the same body, but no two next to each other carry it the same way. */
public final class WalkerRig extends Biped {
    private static final int HUNT = 0;
    private static final int JERK = 1;
    private static final int MANNERS = 5;

    WalkerRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 1.0F);
        stride.ground(14.0F, 27.0F).speed(0.06F, 0.23F).grip(0.68F, 0.45F).lift(1.0F, 3.0F).ankle(24.0F, 10.0F).settle(8.0F).drag(0.8F);
        limp = 0.9F;
        sway = 1.4F;
        hipRoll = 4.5F;
        chestRoll = 3.5F;
        armSwing = 8.0F;
        foreSwing = 6.0F;
        runArm = 8.0F;
        runFore = 6.0F;
        runLean = 12.0F;
        steady = 0.5F;
        loose = 0.75F;
        flinch = 7.0F;
    }

    private static int manner(Motion motion) {
        return (int) (motion.seed * 7.31F % 1.0F * MANNERS);
    }

    private static int side(Motion motion) {
        return motion.seed * 3.17F % 1.0F < 0.5F ? LEFT : RIGHT;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        boolean hunts = cue.angry && !cue.dead;
        if (hunts && motion.extra(HUNT, 1.0F) == 0.0F) {
            motion.stop("moan");
            motion.play("wake");
        }
        motion.ease(HUNT, hunts ? 1.0F : 0.0F, 0.12F, 0.05F);
        int beat = cue.age + (int) (motion.seed * 97.0F);
        if (!hunts && !cue.dead && beat % 340 == 0) {
            motion.play("moan");
        }
        motion.ease(JERK, !cue.dead && (beat / 3) * 7919 % 53 < 2 ? 1.0F : 0.0F, 1.0F, 0.3F);
        boolean back = side(motion) == LEFT;
        motion.hold("death", cue.dead && !back);
        motion.hold("fall", cue.dead && back);
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        super.live(motion, cue, partial, time);
        float hunt = Ease.smooth(motion.extra(HUNT, partial));
        carry(manner(motion), side(motion), 1.0F - 0.75F * hunt, time);
        if (hunt > 0.0F) {
            reach(motion, time, hunt, motion.phase(partial) * motion.going(partial));
        }
    }

    /** What has gone wrong with this one. */
    private void carry(int manner, int s, float by, float time) {
        float m = SIDES[s];
        float slow = sin(time * 0.53F);
        switch (manner) {
            case 0 -> {
                // the head has become too heavy
                pose.turn(neck, 6.0F * by, 0.0F, m * 8.0F * by);
                pose.turn(head, 8.0F * by, 5.0F * slow * by, m * (17.0F + 4.0F * slow) * by);
                pose.turn(clav[s], 0.0F, 0.0F, m * 3.0F * by);
            }
            case 1 -> {
                // bent over, the arms hang in front of the knees
                pose.turn(waist, 12.0F * by, 0.0F, 0.0F);
                pose.turn(chest, 15.0F * by, 0.0F, m * 3.0F * by);
                pose.turn(neck, -6.0F * by, 0.0F, 0.0F);
                pose.turn(head, (-17.0F + 3.0F * slow) * by, 0.0F, m * 5.0F * by);
                both(arm, -19.0F * by, 0.0F, 0.0F);
                both(fore, (6.0F + 3.0F * slow) * by, 0.0F, 0.0F);
            }
            case 2 -> {
                // one hand is always out
                pose.turn(arm[s], (-52.0F + 5.0F * slow) * by, 0.0F, m * 4.0F * by);
                pose.turn(fore[s], -14.0F * by, 0.0F, 0.0F);
                pose.turn(hand[s], (24.0F + 8.0F * sin(time * 1.7F)) * by, 0.0F, 0.0F);
                pose.turn(chest, 3.0F * by, m * 7.0F * by, 0.0F);
                pose.turn(head, 0.0F, m * -5.0F * by, m * -7.0F * by);
            }
            case 3 -> {
                // the shoulder is out of its joint
                pose.turn(chest, 4.0F * by, m * -6.0F * by, m * 7.0F * by);
                pose.turn(arm[s], 20.0F * by, 0.0F, m * 13.0F * by);
                pose.turn(fore[s], (-58.0F + 4.0F * slow) * by, m * 20.0F * by, 0.0F);
                pose.turn(hand[s], -30.0F * by, 0.0F, 0.0F);
                pose.turn(neck, 0.0F, m * 7.0F * by, m * -4.0F * by);
                pose.turn(head, -6.0F * by, m * 9.0F * by, m * -10.0F * by);
            }
            default -> {
                // walks in its sleep
                for (int k = 0; k < 2; k++) {
                    pose.turn(arm[k], (-44.0F - k * 9.0F + 3.0F * sin(time * 0.7F + k * 2.0F)) * by, 0.0F, 0.0F);
                    pose.turn(fore[k], (-9.0F + k * 5.0F) * by, 0.0F, 0.0F);
                    pose.turn(hand[k], (34.0F + 6.0F * sin(time * 0.9F + k)) * by, 0.0F, 0.0F);
                }
                pose.turn(head, 7.0F * by, 0.0F, m * 6.0F * by);
            }
        }
    }

    /** Hands towards the living. Not everyone gets both of them up. */
    private void reach(Motion motion, float time, float by, float step) {
        int manner = manner(motion);
        int bad = manner == 3 ? side(motion) : -1;
        for (int s = 0; s < 2; s++) {
            float beat = time * 3.6F + s * 2.3F + motion.seed;
            float claw = sin(beat) + 0.5F * sin(beat * 1.9F);
            float up = s == bad ? 0.35F : 1.0F;
            pose.turn(arm[s], (-76.0F - s * 8.0F + 5.0F * claw + 5.0F * sin(TURN * step + s * 3.0F)) * by * up, -SIDES[s] * (8.0F - 3.0F * claw) * by, SIDES[s] * 5.0F * by);
            pose.turn(fore[s], (-4.0F - 7.0F * claw) * by, 0.0F, 0.0F);
            pose.turn(hand[s], (-4.0F + 15.0F * sin(beat * 1.3F + 1.0F)) * by, 0.0F, SIDES[s] * 6.0F * claw * by);
            pose.turn(clav[s], 0.0F, -SIDES[s] * 8.0F * by * up, 0.0F);
        }
        pose.turn(chest, 5.0F * by, 0.0F, 0.0F);
        pose.turn(neck, 5.0F * by, 0.0F, 0.0F);
        pose.turn(head, -8.0F * by, 0.0F, 0.0F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float jerk = motion.extra(JERK, partial) * (1.0F - 0.5F * motion.running(partial));
        pose.turn(head, -4.0F * jerk, 12.0F * jerk, -9.0F * jerk);
        pose.turn(arm[RIGHT], -6.0F * jerk, 0.0F, 6.0F * jerk);
        pose.turn(fore[RIGHT], -11.0F * jerk, 0.0F, 0.0F);
    }
}
