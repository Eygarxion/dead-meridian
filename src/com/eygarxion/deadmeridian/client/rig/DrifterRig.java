package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class DrifterRig extends Biped {
    private static final int LEAP = 3;
    private static final int FLURRY = 6;
    private static final int TWITCH = 0;

    DrifterRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.95F);
        stride.ground(46.0F, 82.0F).speed(0.14F, 0.34F).grip(0.62F, 0.4F).lift(4.0F, 9.0F).ankle(38.0F, 16.0F).settle(9.0F);
        sway = 1.6F;
        armSwing = 24.0F;
        runLean = 22.0F;
        runArm = 26.0F;
        runFore = 14.0F;
        loose = 0.9F;
        flinch = 4.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int action = cue.dead ? 0 : cue.action;
        motion.act(action, "", "dash", "crouch", "leap", "cling", "scream", "flurry");
        motion.hold("dive", action == LEAP && motion.rising() < -0.02F);
        float at = motion.time("flurry", 1.0F);
        motion.hold("claws", action == FLURRY && at > 5.0F && at < 31.0F);
        motion.hold("death", cue.dead);
        // now and then the head snaps to the side as if something had called it
        float t = cue.age + motion.seed * 40.0F;
        motion.ease(TWITCH, action == 0 && (int) (t / 5.0F) * 7919 % 23 == 0 ? 1.0F : 0.0F, 1.0F, 0.3F);
    }

    @Override
    protected void arms(Motion motion, float slow, float fast, float phase, float twice) {
        super.arms(motion, slow, fast, phase, twice);
        // at a run the long arms are thrown back and only trail behind
        both(arm, 52.0F * fast, 0.0F, 20.0F * fast);
        both(fore, 8.0F * fast, 0.0F, 0.0F);
        both(hand, -18.0F * fast, 0.0F, 0.0F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float twitch = motion.extra(TWITCH, partial);
        pose.turn(head, -6.0F * twitch, 22.0F * twitch, 18.0F * twitch);
        float scream = motion.weight("scream", partial) * Ease.window(motion.time("scream", partial), 0.0F, 3.0F, 25.0F, 32.0F);
        float cling = motion.weight("cling", partial);
        if (scream > 0.0F || cling > 0.0F) {
            pose.turn(head, 2.0F * sin(time * 58.0F) * scream, 5.0F * sin(time * 47.0F) * scream, (6.0F * scream + 3.0F * cling) * sin(time * 40.0F));
            pose.turn(jaw, 5.0F * sin(time * 61.0F) * scream, 0.0F, 0.0F);
            both(arm, 0.0F, 0.0F, 2.5F * sin(time * 52.0F) * scream);
        }
    }
}
