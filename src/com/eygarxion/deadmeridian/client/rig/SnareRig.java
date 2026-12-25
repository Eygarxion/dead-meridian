package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;
import org.joml.Vector3f;

public final class SnareRig extends Climber {
    private static final int AIM = 1;
    private static final int PULL = 2;
    private static final int OUT = 0;

    private final int upperNeck = bone("neck2");
    private final int[] tongue = {bone("tongue1"), bone("tongue2"), bone("tongue3")};

    SnareRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.94F);
        stride.ground(27.0F, 38.0F).speed(0.12F, 0.3F).grip(0.62F, 0.44F).lift(2.4F, 4.6F).ankle(34.0F, 10.0F).settle(8.0F);
        armSwing = 22.0F;
        loose = 0.8F;
        flinch = 6.0F;
        wall = 6.8F;
        round = 22.0F;
        handHigh = 34.0F;
        handWide = 5.5F;
        footHigh = 8.0F;
        footWide = 5.0F;
        along = new float[]{-6.0F, -8.0F, -14.0F, -6.0F, 8.0F};
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        int state = cue.dead ? 0 : cue.action;
        motion.act(state, "", "aim", "pull");
        motion.hold("shot", state != AIM && cue.reach && !cue.dead);
        motion.hold("death", cue.dead);
        motion.ease(OUT, cue.reach ? 1.0F : 0.0F, 1.0F, 1.0F);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float still = 1.0F - motion.weight("aim", partial);
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float side = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        float bounce = motion.spring(Motion.UP, Motion.MIDDLE, partial);
        // the neck is a snake with a head on it
        pose.turn(neck, 2.0F * sin(time * 1.1F) * still, 5.0F * sin(time * 0.7F) * still, 3.0F * sin(time * 0.9F) * still);
        pose.turn(upperNeck, 3.0F * sin(time * 1.1F - 1.0F) * still + bounce * 0.8F, 6.0F * sin(time * 0.7F - 1.0F) * still, -side * 0.5F);
        for (int i = 0; i < 3; i++) {
            float lag = i * 0.7F;
            pose.turn(tongue[i], (3.0F + 4.0F * i) * sin(time * 1.6F - lag) + ahead * (0.7F + 0.5F * i) + bounce * 1.5F, 0.0F, (3.0F + 3.0F * i) * sin(time * 1.1F - lag) - side * (0.8F + 0.6F * i));
        }
        float aim = motion.weight("aim", partial) * Ease.ramp(motion.time("aim", partial), 4.0F, 17.0F);
        float pull = motion.weight("pull", partial);
        if (aim > 0.0F) {
            float shake = sin(time * 49.0F) * aim;
            pose.turn(head, shake * 1.6F, shake * 1.4F, 0.0F);
        }
        if (pull > 0.0F) {
            float heave = sin(time * 11.0F) * pull;
            pose.turn(waist, -3.0F * heave, 0.0F, 0.0F);
            pose.turn(chest, -5.0F * heave, 0.0F, 0.0F);
            pose.turn(neck, -4.0F * heave, 0.0F, 0.0F);
            pose.shift(hips, 0.0F, -0.8F * heave, -0.9F * heave);
        }
        // the one that is thrown is drawn on its own
        float out = motion.extra(OUT, partial);
        if (out > 0.0F) {
            pose.swell(tongue[0], Math.max(0.001F, 1.0F - out));
        }
    }

    /** Where the tongue leaves the mouth, in model space. */
    public Vector3f mouth(Vector3f into) {
        return pose.world(tongue[0]).getTranslation(into);
    }

    /** A spot on the texture with the colour of the tongue. */
    public float[] flesh() {
        float[] quads = bones.quads[tongue[1]];
        return new float[]{(quads[3] + quads[13]) * 0.5F, (quads[4] + quads[14]) * 0.5F};
    }
}
