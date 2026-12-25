package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class RunnerRig extends Biped {
    private static final int TWITCH = 0;

    RunnerRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.94F);
        stride.ground(18.0F, 38.0F).speed(0.1F, 0.3F).grip(0.62F, 0.3F).lift(1.6F, 4.8F).ankle(34.0F, 14.0F).settle(6.0F);
        runLean = 22.0F;
        runBob = 0.9F;
        runArm = 40.0F;
        runFore = 34.0F;
        runYaw = 12.0F;
        chestYaw = 8.0F;
        steady = 0.6F;
        flinch = 8.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.hold("death", cue.dead);
        int beat = (int) ((cue.age + motion.seed * 60.0F) / 3.0F);
        motion.ease(TWITCH, !cue.dead && beat * 7919 % 17 < 2 ? 1.0F : 0.0F, 1.0F, 0.34F);
    }

    @Override
    protected void arms(Motion motion, float slow, float fast, float phase, float twice) {
        super.arms(motion, slow, fast, phase, twice);
        // one hand is already out for whoever runs in front
        pose.turn(arm[RIGHT], -30.0F * fast, -6.0F * fast, 0.0F);
        pose.turn(fore[RIGHT], 22.0F * fast, 0.0F, 0.0F);
        pose.turn(hand[RIGHT], -16.0F * fast, 0.0F, 0.0F);
        pose.turn(arm[LEFT], 10.0F * fast, 0.0F, -8.0F * fast);
        pose.turn(jaw, 10.0F * fast, 0.0F, 0.0F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        // cannot stand still, not even while it stands
        float twitch = motion.extra(TWITCH, partial) * (1.0F - 0.6F * motion.running(partial));
        pose.turn(head, 5.0F * twitch, -17.0F * twitch, 11.0F * twitch);
        pose.turn(chest, 0.0F, 4.0F * twitch, 0.0F);
        pose.turn(arm[LEFT], -12.0F * twitch, 0.0F, -5.0F * twitch);
        pose.turn(fore[LEFT], -16.0F * twitch, 0.0F, 0.0F);
    }
}
