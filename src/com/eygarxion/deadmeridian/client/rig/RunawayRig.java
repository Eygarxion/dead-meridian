package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;
import org.joml.Quaternionf;

/** Crouches and lurks on two legs, but drops onto all fours as soon as it hunts. */
public final class RunawayRig extends Climber {
    private static final int LEAP = 2;
    private static final int PIN = 4;

    private final Quaternionf palm = new Quaternionf();

    RunawayRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 1.05F);
        // where the hands strike the ground at a gallop
        arms[LEFT].home.set(-9.5F, 6.5F, -27.0F);
        arms[RIGHT].home.set(9.5F, 6.5F, -27.0F);
        legs = new Limb[]{legs[LEFT], legs[RIGHT], arms[LEFT], arms[RIGHT]};
        stride.ground(38.0F, 92.0F).speed(0.14F, 0.36F).grip(0.6F, 0.3F).lift(4.0F, 9.0F).ankle(36.0F, 10.0F).settle(6.0F)
                .gallop(0.0F, 0.12F, 0.5F, 0.63F);
        sway = 1.4F;
        armSwing = 26.0F;
        flinch = 4.0F;
        runLean = 0.0F;
        runBob = 0.0F;
        runArm = 0.0F;
        runFore = 0.0F;
        runYaw = 5.0F;
        wall = 10.5F;
        round = 34.0F;
        handHigh = 52.0F;
        handWide = 10.0F;
        footHigh = 11.0F;
        footWide = 10.0F;
        along = new float[]{-26.0F, -12.0F, -8.0F, 0.0F, 16.0F};
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int action = cue.dead ? 0 : cue.action;
        motion.act(action, "", "crouch", "leap", "screech", "pin");
        motion.hold("dive", action == LEAP && motion.rising() < -0.02F);
        motion.hold("death", cue.dead);
    }

    @Override
    protected void strike(Motion motion, boolean right) {
        if (motion.action == PIN) {
            motion.stop(right ? "maul_l" : "maul_r");
            motion.play(right ? "maul_r" : "maul_l");
        } else {
            super.strike(motion, right);
        }
    }

    @Override
    protected float bears(int limb, Motion motion, float partial) {
        return limb < 2 ? 1.0F : gallop(motion, partial);
    }

    /** Flat on the ground with the fingers ahead, hanging like a paw in between. */
    @Override
    protected Quaternionf palm(Footing hand) {
        return palm.rotationY((float) Math.toRadians(-hand.yaw)).rotateX((float) Math.toRadians(52.0F - 96.0F * hand.lifted));
    }

    private float gallop(Motion motion, float partial) {
        return Ease.ramp(motion.running(partial), 0.35F, 0.9F) * motion.going(partial);
    }

    @Override
    protected void walk(Motion motion, float partial) {
        super.walk(motion, partial);
        float by = gallop(motion, partial);
        if (by <= 0.0F) {
            return;
        }
        float phase = motion.phase(partial);
        // the front goes up while the hind legs push, the back bends when all four come together
        float rock = sin(TURN * (phase - 0.04F));
        float gather = cos(TURN * (phase - 0.93F));
        pose.shift(hips, 0.0F, (-3.0F + 2.0F * cos(TURN * 2.0F * (phase - 0.42F))) * by, 0.0F);
        pose.turn(hips, (22.0F - 8.0F * rock) * by, 0.0F, 0.0F);
        pose.turn(waist, (8.0F + 12.0F * gather) * by, 0.0F, 0.0F);
        pose.turn(chest, (3.0F + 9.0F * gather) * by, 0.0F, 0.0F);
        pose.turn(neck, (-10.0F - 6.0F * gather + 3.0F * rock) * by, 0.0F, 0.0F);
        pose.turn(head, (-20.0F - 10.0F * gather + 4.0F * rock) * by, 0.0F, 0.0F);
        pose.turn(jaw, (10.0F + 6.0F * gather) * by, 0.0F, 0.0F);
        both(clav, 0.0F, 0.0F, -4.0F * gather * by);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float screech = motion.weight("screech", partial) * Ease.window(motion.time("screech", partial), 3.0F, 8.0F, 27.0F, 34.0F);
        float pin = motion.weight("pin", partial);
        if (screech > 0.0F) {
            pose.turn(head, 2.0F * sin(time * 54.0F) * screech, 7.0F * sin(time * 23.0F) * screech, 4.0F * sin(time * 47.0F) * screech);
            pose.turn(jaw, 6.0F * sin(time * 58.0F) * screech, 0.0F, 0.0F);
        }
        if (pin > 0.0F) {
            pose.turn(head, 7.0F * sin(time * 11.0F) * pin, 9.0F * sin(time * 7.3F) * pin, 8.0F * sin(time * 9.1F) * pin);
            pose.turn(jaw, Math.max(0.0F, sin(time * 17.0F)) * 22.0F * pin, 0.0F, 0.0F);
        }
    }
}
