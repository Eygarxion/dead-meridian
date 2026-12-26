package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class SwollenRig extends Biped {
    private static final int HICCUP = 0;

    private final int belly = bone("belly");

    SwollenRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.97F);
        stride.ground(12.0F, 18.0F).speed(0.06F, 0.18F).grip(0.68F, 0.52F).lift(1.6F, 2.4F).ankle(20.0F, 12.0F).settle(8.0F);
        sway = 1.2F;
        hipRoll = -5.0F;
        chestRoll = 4.0F;
        armSwing = 14.0F;
        lean = -2.0F;
        flinch = 6.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.hold("burst", cue.dead);
        int beat = (cue.age + (int) (motion.seed * 50.0F)) % 97;
        motion.ease(HICCUP, beat < 3 && !cue.dead ? 1.0F : 0.0F, 0.6F, 0.22F);
        if (beat == 0 && !cue.dead) {
            motion.springs[Motion.UP][Motion.TIGHT].push(2.4F);
        }
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float bounce = motion.spring(Motion.UP, Motion.TIGHT, partial) + motion.spring(Motion.UP, Motion.MIDDLE, partial) * 0.6F;
        float side = motion.spring(Motion.SIDE, Motion.TIGHT, partial);
        float ahead = motion.spring(Motion.AHEAD, Motion.TIGHT, partial);
        float hiccup = motion.extra(HICCUP, partial);
        float fill = Ease.ramp(motion.time("burst", partial), 0.0F, 13.0F) * motion.weight("burst", partial);
        float gas = 0.018F * sin(time * 1.8F) + 0.006F * sin(time * 7.0F);
        float boil = fill * 0.05F * sin(time * 52.0F);
        pose.scale(belly, 1.0F + gas + bounce * 0.012F + fill * 0.52F + boil, 1.0F + gas - bounce * 0.018F + fill * 0.34F - boil,
                1.0F + gas + bounce * 0.014F + fill * 0.62F + boil);
        pose.shift(belly, side * 0.05F, -bounce * 0.07F - fill * 0.8F, -fill * 0.6F);
        pose.turn(belly, ahead * 0.35F, 0.0F, -side * 0.8F);
        pose.turn(chest, -4.0F * hiccup, 0.0F, 0.0F);
        pose.turn(head, -9.0F * hiccup, 0.0F, 0.0F);
        pose.turn(jaw, 16.0F * hiccup, 0.0F, 0.0F);
        if (fill > 0.0F) {
            float shake = sin(time * 71.0F) * fill;
            pose.swell(chest, 1.0F + 0.07F * fill);
            pose.turn(hips, shake * 1.6F, 0.0F, shake * 2.2F);
            pose.turn(head, 0.0F, 6.0F * sin(time * 43.0F) * fill, 0.0F);
        }
    }

    @Override
    public float glow(Motion motion, Cue cue, float partial, float time) {
        return 0.9F + 0.1F * sin(time * 1.8F) + 0.9F * Ease.ramp(motion.time("burst", partial), 2.0F, 13.0F) * motion.weight("burst", partial);
    }
}
