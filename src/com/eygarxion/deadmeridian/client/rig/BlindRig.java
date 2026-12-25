package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** Finds its way by ear, with its hands out in front. */
public final class BlindRig extends Biped {
    private final int growth = bone("growth");
    private final int frontGown = bone("gown_f");
    private final int backGown = bone("gown_b");

    BlindRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.88F);
        stride.ground(15.0F, 28.0F).speed(0.07F, 0.24F).grip(0.66F, 0.44F).lift(1.2F, 2.8F).ankle(24.0F, 8.0F).settle(8.0F).drag(0.7F);
        limp = 0.7F;
        armSwing = 5.0F;
        foreSwing = 4.0F;
        runArm = 8.0F;
        runFore = 6.0F;
        runLean = 12.0F;
        flinch = 7.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.hold("listen", cue.flag && !cue.dead);
        motion.hold("death", cue.dead);
    }

    @Override
    protected void arms(Motion motion, float slow, float fast, float phase, float twice) {
        super.arms(motion, slow, fast, phase, twice);
        float by = slow + fast;
        float feel = TURN * phase * 0.5F;
        for (int s = 0; s < 2; s++) {
            float sweep = sin(TURN * phase + s * 2.2F);
            pose.turn(arm[s], (-34.0F - 9.0F * cos(TURN * phase + s * 2.6F) - 14.0F * fast) * by, SIDES[s] * (4.0F + 9.0F * sweep) * by, SIDES[s] * (4.0F + 5.0F * sweep) * by);
            pose.turn(fore[s], (8.0F - 8.0F * sweep) * by, 0.0F, 0.0F);
            pose.turn(hand[s], (-26.0F + 12.0F * sin(TURN * phase * 2.0F + s * 1.9F)) * by, 0.0F, 0.0F);
        }
        pose.turn(head, -4.0F * by, 9.0F * sin(feel * 2.0F + 0.6F) * by, 6.0F * cos(feel * 2.0F) * by);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float listen = motion.weight("listen", partial);
        if (listen > 0.0F) {
            // turns one ear and then the other
            float ear = Ease.clamp(sin(time * 3.6F) * 2.2F, -1.0F, 1.0F);
            pose.turn(head, 0.0F, 17.0F * ear * listen, -15.0F * ear * listen);
            pose.turn(neck, 0.0F, 7.0F * ear * listen, -5.0F * ear * listen);
        }
        float pulse = 0.03F * sin(time * 2.4F) + 0.012F * sin(time * 5.3F);
        pose.swell(growth, 1.0F + pulse + Math.abs(motion.flinch.at(partial)) * 0.012F);
        float going = motion.going(partial);
        float step = cos(TURN * motion.phase(partial)) * going;
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float side = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        pose.turn(frontGown, -9.0F * going - 5.0F * Math.abs(step) + ahead * 0.7F, 0.0F, -side * 0.6F);
        pose.turn(backGown, 8.0F * going + 5.0F * Math.abs(step) + ahead * 0.8F, 0.0F, -side * 0.6F);
    }
}
