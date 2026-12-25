package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** A child that has been crying for a very long time. */
public final class ScreamerRig extends Biped {
    private static final int WIPE = 0;

    private final int hair = bone("hair_b");

    ScreamerRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.85F);
        stride.ground(4.6F, 7.0F).speed(0.06F, 0.2F).grip(0.62F, 0.46F).lift(0.9F, 1.4F).ankle(10.0F, 6.0F).settle(5.0F);
        sway = 0.4F;
        bob = 0.15F;
        hipYaw = 9.0F;
        hipRoll = -6.0F;
        chestRoll = 0.0F;
        chestYaw = 4.0F;
        lean = 2.0F;
        armSwing = 16.0F;
        foreSwing = 6.0F;
        steady = 0.5F;
        flinch = 9.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int state = cue.dead ? 0 : cue.action;
        motion.hold("alert", state == 1);
        motion.hold("death", cue.dead);
        if (state != 2) {
            motion.stop("scream");
        }
        int beat = (cue.age + (int) (motion.seed * 70.0F)) % 211;
        motion.ease(WIPE, state == 0 && beat < 44 && !cue.dead ? 1.0F : 0.0F, 0.12F, 0.12F);
    }

    @Override
    protected void strike(Motion motion, boolean right) {
        motion.play("scream");
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        super.live(motion, cue, partial, time);
        // sobs come in fits, with a pause to breathe in between
        float fit = Ease.clamp(sin(time * 1.4F) * 2.0F, 0.0F, 1.0F);
        float sob = Math.max(0.0F, sin(time * 17.0F)) * fit;
        pose.shift(chest, 0.0F, 0.14F * sob, 0.0F);
        pose.turn(chest, 3.0F * sob, 0.0F, 0.0F);
        pose.turn(head, 7.0F * fit + 3.0F * sob, 0.0F, 0.0F);
        pose.turn(jaw, -8.0F + 12.0F * sob, 0.0F, 0.0F);
        both(clav, 0.0F, 0.0F, 5.0F * sob);
        float wipe = Ease.smooth(motion.extra(WIPE, partial)) * (1.0F - motion.going(partial));
        if (wipe > 0.0F) {
            float rub = sin(time * 9.0F) * wipe;
            pose.turn(arm[RIGHT], (-62.0F + 5.0F * rub) * wipe, -34.0F * wipe, -22.0F * wipe);
            pose.turn(fore[RIGHT], (-62.0F + 8.0F * rub) * wipe, 0.0F, 0.0F);
            pose.turn(head, 9.0F * wipe, (8.0F + 4.0F * rub) * wipe, 0.0F);
        }
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float fear = motion.weight("alert", partial);
        float at = motion.time("scream", partial);
        float scream = motion.weight("scream", partial) * Ease.window(at, 3.0F, 6.0F, 44.0F, 55.0F);
        if (fear > 0.0F) {
            float shiver = sin(time * 58.0F) * fear;
            pose.turn(chest, 0.0F, shiver * 1.6F, shiver * 1.2F);
            pose.turn(head, 4.0F * sin(time * 8.0F) * fear, shiver * 2.4F, 0.0F);
        }
        if (scream > 0.0F) {
            float gasp = sin(time * 15.0F);
            pose.turn(head, (2.4F * gasp + 2.0F * sin(time * 67.0F)) * scream, 3.0F * sin(time * 49.0F) * scream, 3.0F * sin(time * 38.0F) * scream);
            pose.turn(jaw, (4.0F * gasp + 5.0F * sin(time * 61.0F)) * scream, 0.0F, 0.0F);
            both(arm, 0.0F, 0.0F, 4.0F * sin(time * 53.0F) * scream);
            pose.shift(hips, 0.0F, 0.1F * sin(time * 53.0F) * scream, 0.0F);
        }
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float bounce = motion.spring(Motion.UP, Motion.MIDDLE, partial);
        // hair falls straight down, so it leaves the neck when the head goes back
        float back = pose.turn[head * 3] + pose.turn[neck * 3] + pose.turn[chest * 3];
        pose.turn(hair, Ease.clamp(-back * 0.75F, -8.0F, 46.0F) + ahead * 0.8F + bounce * 1.4F + 2.0F * sin(time * 1.6F), 0.0F, -motion.spring(Motion.SIDE, Motion.SOFT, partial) * 0.8F);
    }
}
