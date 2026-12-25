package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class MeltdownRig extends Biped {
    private final int pack = bone("pack");
    private final int upperHose = bone("hose_a");
    private final int lowerHose = bone("hose_b");

    MeltdownRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 1.0F);
        stride.ground(30.0F, 40.0F).speed(0.1F, 0.22F).grip(0.68F, 0.54F).lift(3.6F, 6.0F).ankle(26.0F, 14.0F).settle(11.0F);
        sway = 2.6F;
        hipRoll = 4.0F;
        chestRoll = 4.0F;
        bob = 0.0F;
        armSwing = 13.0F;
        flinch = 2.0F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.act(cue.dead ? 0 : cue.action, "", "lob", "vent");
        motion.hold("death", cue.dead);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float side = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        float bounce = motion.spring(Motion.UP, Motion.TIGHT, partial);
        pose.turn(upperHose, ahead * 0.9F + 2.0F * sin(time * 1.8F), 0.0F, -side * 1.6F);
        pose.turn(lowerHose, ahead * 0.7F, 0.0F, side * 1.4F);
        pose.turn(pack, ahead * 0.15F + bounce * 0.5F, 0.0F, side * 0.3F);
        float strain = Ease.window(motion.time("vent", partial), 2.0F, 14.0F, 16.5F, 26.0F) * motion.weight("vent", partial);
        if (strain > 0.0F) {
            float shake = sin(time * 62.0F) * strain;
            pose.turn(chest, 0.0F, shake * 1.2F, shake);
            pose.turn(head, 0.0F, -shake * 1.6F, 0.0F);
            both(arm, 0.0F, 0.0F, shake * 1.5F);
        }
    }

    /** The waste under the skin breathes, flares before a throw, blazes when it vents and is spent for a while after that. */
    @Override
    public float glow(Motion motion, Cue cue, float partial, float time) {
        float calm = 0.86F + 0.14F * sin(time * 1.8F);
        float lob = motion.weight("lob", partial) * Ease.window(motion.time("lob", partial), 2.0F, 12.0F, 15.0F, 24.0F);
        float at = motion.time("vent", partial);
        float vent = motion.weight("vent", partial) * (Ease.window(at, 0.0F, 16.0F, 18.0F, 25.0F) * 1.1F - Ease.window(at, 20.0F, 26.0F, 30.0F, 34.0F) * 0.4F);
        return Math.max(0.0F, calm + 0.5F * lob + vent) * (1.0F - 0.8F * Ease.ramp(motion.time("death", partial), 8.0F, 40.0F));
    }
}
