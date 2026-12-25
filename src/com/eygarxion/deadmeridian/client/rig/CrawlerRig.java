package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** What is left of someone from the waist up. Two arms do all the work. */
public final class CrawlerRig extends Rig {
    private static final int LEFT = 0;
    private static final int RIGHT = 1;

    private final int root = bone("root");
    private final int chest = bone("chest");
    private final int waist = bone("waist");
    private final int neck = bone("neck");
    private final int head = bone("head");
    private final int jaw = bone("jaw");
    private final int[] tail = {bone("tail1"), bone("tail2"), bone("tail3")};
    private final int[] clav = {bone("clav_l"), bone("clav_r")};
    private final int[] hand = {bone("hand_l"), bone("hand_r")};

    CrawlerRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.9F);
        legs = new Limb[]{new Limb(bones, "arm_l", "fore_l", "hand_l", true), new Limb(bones, "arm_r", "fore_r", "hand_r", true)};
        stride.ground(15.0F, 20.0F).speed(0.05F, 0.16F).grip(0.62F, 0.56F).lift(2.4F, 3.2F).ankle(0.0F, 0.0F).settle(9.0F);
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        if (cue.hurts != motion.hurts) {
            motion.hurts = cue.hurts;
            motion.flinchSide = -motion.flinchSide;
            motion.flinch.push(3.6F);
        }
        if (cue.strikes != motion.strikes) {
            motion.strikes = cue.strikes;
            motion.play("bite");
        }
        motion.hold("death", cue.dead);
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        float breath = sin(time * 1.9F);
        pose.turn(chest, -1.2F * breath, 1.5F * sin(time * 0.5F), 0.0F);
        pose.turn(waist, 1.6F * breath, 0.0F, 0.0F);
        pose.turn(neck, 1.0F * sin(time * 1.9F - 0.6F), 0.0F, 0.0F);
        pose.turn(head, 2.0F * sin(time * 0.9F), 7.0F * sin(time * 0.6F) + 3.0F * sin(time * 1.7F), 4.0F * sin(time * 0.45F));
        pose.turn(jaw, 5.0F + 6.0F * sin(time * 1.9F - 1.0F), 0.0F, 0.0F);
        float going = motion.going(partial);
        if (going <= 0.0F) {
            return;
        }
        float phase = motion.phase(partial);
        // the left hand holds from 0 to a good half: the body leans over it, rolls and is dragged past it
        float pull = cos(TURN * (phase - 0.31F));
        float heave = cos(TURN * 2.0F * (phase - 0.25F));
        pose.shift(root, -0.7F * pull * going, 0.5F * heave * going, 1.1F * sin(TURN * 2.0F * (phase - 0.1F)) * going);
        pose.turn(chest, (-4.0F * heave - 3.0F) * going, 9.0F * cos(TURN * phase) * going, 7.0F * pull * going);
        pose.turn(waist, 3.0F * heave * going, -10.0F * cos(TURN * phase - 0.6F) * going, -4.0F * pull * going);
        pose.turn(head, (4.0F * heave + 3.0F) * going, -7.0F * cos(TURN * phase) * going, -7.0F * pull * going);
        for (int s = 0; s < 2; s++) {
            float out = (s == LEFT ? 1.0F : -1.0F) * cos(TURN * (phase + 0.12F));
            pose.turn(clav[s], 0.0F, (s == LEFT ? 1.0F : -1.0F) * 9.0F * out * going, 0.0F);
        }
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        float wide = Ease.clamp(cue.lookYaw, -70.0F, 70.0F);
        pose.turn(chest, 0.0F, wide * 0.1F, 0.0F);
        pose.turn(neck, cue.lookPitch * 0.3F, wide * 0.3F, 0.0F);
        pose.turn(head, cue.lookPitch * 0.4F, wide * 0.5F, wide * -0.05F);
        float twist = motion.spring(Motion.TWIST, Motion.SOFT, partial);
        float side = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        float going = motion.going(partial);
        float phase = motion.phase(partial);
        // what hangs behind keeps its own course for a while
        pose.turn(waist, 0.0F, twist * 0.5F, 0.0F);
        for (int i = 0; i < 3; i++) {
            pose.turn(tail[i], 0.0F, twist * 0.6F + 6.0F * sin(time * 0.9F - i * 0.7F) * (1.0F - 0.6F * going) - 8.0F * cos(TURN * phase - 1.1F - i * 0.8F) * going, -side * 0.4F);
        }
        float back = motion.flinch.at(partial);
        pose.turn(chest, -back * 0.7F, back * motion.flinchSide * 1.2F, back * motion.flinchSide * 0.8F);
        pose.turn(head, -back * 1.8F, back * motion.flinchSide * -1.5F, 0.0F);
        pose.turn(jaw, Math.abs(back) * 2.0F, 0.0F, 0.0F);
        float bite = motion.weight("bite", partial);
        if (bite > 0.0F) {
            pose.turn(jaw, 5.0F * sin(time * 40.0F) * bite, 0.0F, 0.0F);
        }
    }

    @Override
    protected void stand(Motion motion, Cue cue, float partial, float held) {
        pose.shift(root, 0.0F, motion.sink(partial), 0.0F);
    }

    private static float sin(float value) {
        return (float) Math.sin(value);
    }

    private static float cos(float value) {
        return (float) Math.cos(value);
    }
}
