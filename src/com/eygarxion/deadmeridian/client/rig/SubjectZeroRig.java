package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** Stands and walks like a man, only a little too calm. What is wrong with it shows in the moments between. */
public final class SubjectZeroRig extends Biped {
    private static final int TWITCH = 0;
    private static final int TWITCH_ARM = 1;

    private final int collar = bone("chain_n");
    private final int[] cuffs = pair("chain_a");
    private final int[] irons = pair("chain_f");

    SubjectZeroRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.98F);
        stride.ground(32.0F, 48.0F).speed(0.12F, 0.32F).grip(0.62F, 0.5F).lift(2.2F, 4.5F).ankle(34.0F, 16.0F).settle(9.0F);
        sway = 0.8F;
        hipYaw = 5.0F;
        chestYaw = 3.0F;
        armSwing = 9.0F;
        foreSwing = 6.0F;
        lean = 1.0F;
        runLean = 6.0F;
        runArm = 14.0F;
        runFore = 8.0F;
        runBob = 0.6F;
        steady = 1.0F;
        flinch = 3.0F;
        breath = 0.7F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int action = cue.dead ? 0 : cue.action;
        motion.act(action, "", "pulse", "blink", "laugh");
        motion.hold("death", cue.dead);
        int beat = (int) ((cue.age + motion.seed * 60.0F) / 4.0F);
        motion.ease(TWITCH, action == 0 && beat * 7919 % 29 < 2 ? 1.0F : 0.0F, 1.0F, 0.4F);
        motion.ease(TWITCH_ARM, action == 0 && beat * 6101 % 37 == 0 ? 1.0F : 0.0F, 1.0F, 0.3F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float twitch = motion.extra(TWITCH, partial);
        float arm = motion.extra(TWITCH_ARM, partial);
        pose.turn(head, 4.0F * twitch, -14.0F * twitch, -20.0F * twitch);
        pose.turn(neck, 0.0F, 0.0F, -8.0F * twitch);
        pose.turn(this.arm[RIGHT], -8.0F * arm, 0.0F, 9.0F * arm);
        pose.turn(fore[RIGHT], -34.0F * arm, 0.0F, 0.0F);
        super.grip(RIGHT, 0.8F * arm);
        float at = motion.time("pulse", partial);
        float charge = motion.weight("pulse", partial) * Ease.window(at, 2.0F, 14.0F, 15.5F, 19.0F);
        if (charge > 0.0F) {
            float shake = sin(time * 64.0F) * charge;
            pose.turn(head, shake * 1.6F, 0.0F, shake * 2.4F);
            both(fore, shake * 2.0F, 0.0F, 0.0F);
        }
        float laugh = motion.weight("laugh", partial) * Ease.window(motion.time("laugh", partial), 3.0F, 8.0F, 30.0F, 38.0F);
        if (laugh > 0.0F) {
            // short thrusts of breath, so the way out is quicker than the way back
            float ha = (float) Math.pow(0.5F + 0.5F * sin(time * 25.0F), 2.0);
            pose.turn(chest, 9.0F * ha * laugh, 0.0F, 0.0F);
            pose.turn(waist, 3.0F * ha * laugh, 0.0F, 0.0F);
            pose.turn(head, 6.0F * ha * laugh, 5.0F * sin(time * 5.0F) * laugh, 7.0F * sin(time * 6.3F) * laugh);
            pose.turn(jaw, 16.0F * ha * laugh, 0.0F, 0.0F);
            both(clav, 0.0F, 0.0F, 9.0F * ha * laugh);
            pose.shift(hips, 0.0F, -0.8F * ha * laugh, 0.0F);
        }
    }

    @Override
    protected void place(Motion motion, Cue cue, float partial, float held) {
        super.place(motion, cue, partial, held);
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float side = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        float step = sin(TURN * motion.phase(partial)) * motion.going(partial);
        // while it gathers its strength the chains lift as if they had no weight
        float lift = motion.weight("pulse", partial) * Ease.window(motion.time("pulse", partial), 3.0F, 13.0F, 15.5F, 21.0F);
        float time = motion.seed + (cue.age + partial) / 20.0F;
        for (int s = 0; s < 2; s++) {
            float drift = 14.0F * sin(time * 3.1F + s * 2.0F) * lift;
            pose.hang(cuffs[s], ahead * 1.3F + 10.0F * step * SIDES[s] + 3.0F * sin(time * 1.7F + s) + drift, -side * 1.5F + SIDES[s] * 128.0F * lift, 0.9F);
            pose.hang(irons[s], ahead + 14.0F * step * SIDES[s] + drift, -side + SIDES[s] * 96.0F * lift, 0.8F);
        }
        pose.hang(collar, ahead * 1.2F + 3.0F * sin(time * 1.3F) + 8.0F * step, -side * 1.4F + 100.0F * lift, 0.85F);
    }

    @Override
    public float glow(Motion motion, Cue cue, float partial, float time) {
        float at = motion.time("pulse", partial);
        float pulse = motion.weight("pulse", partial) * Ease.window(at, 2.0F, 15.5F, 17.0F, 24.0F);
        float flicker = motion.extra(TWITCH, partial) * 0.5F;
        return (1.0F - flicker + pulse) * (1.0F - 0.9F * motion.weight("death", partial) * Ease.ramp(motion.time("death", partial), 20.0F, 36.0F));
    }
}
