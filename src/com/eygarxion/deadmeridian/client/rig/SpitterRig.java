package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class SpitterRig extends Biped {
    private static final int CHARGE = 1;
    private static final int SPIT = 2;
    private static final int FULL = 0;

    private final int throat = bone("throat");

    SpitterRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 1.0F);
        stride.ground(16.0F, 24.0F).speed(0.09F, 0.24F).grip(0.64F, 0.48F).lift(1.6F, 3.0F).ankle(30.0F, 10.0F).settle(7.0F).drag(0.4F);
        limp = 0.5F;
        lean = 6.0F;
        armSwing = 14.0F;
        loose = 0.7F;
        flinch = 7.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int state = cue.dead ? 0 : cue.action;
        motion.act(state, "", "charge", "spit");
        motion.hold("death", cue.dead);
        motion.ease(FULL, state == CHARGE ? 1.0F : 0.0F, 1.0F / 20.0F, state == SPIT ? 0.4F : 0.12F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float full = motion.extra(FULL, partial);
        float bounce = motion.spring(Motion.UP, Motion.MIDDLE, partial);
        float gulp = 0.05F * sin(time * 1.4F) + 0.03F * Math.max(0.0F, sin(time * 2.9F));
        float boil = full * 0.07F * sin(time * 36.0F);
        pose.scale(throat, 1.0F + gulp + full * 0.62F + boil, 1.0F + gulp * 0.6F + full * 0.44F - bounce * 0.02F, 1.0F + gulp + full * 0.8F - boil);
        pose.shift(throat, 0.0F, -full * 0.6F - bounce * 0.05F, full * 1.2F);
        pose.turn(throat, bounce * 1.4F, 0.0F, -motion.spring(Motion.SIDE, Motion.SOFT, partial));
        if (full > 0.0F) {
            float shake = sin(time * 57.0F) * full * full;
            pose.turn(head, shake * 1.4F, shake * 2.0F, 0.0F);
            pose.turn(chest, 0.0F, 0.0F, shake);
        }
    }

    @Override
    public float glow(Motion motion, Cue cue, float partial, float time) {
        return 0.85F + 0.15F * sin(time * 1.4F) + 0.8F * motion.extra(FULL, partial);
    }
}
