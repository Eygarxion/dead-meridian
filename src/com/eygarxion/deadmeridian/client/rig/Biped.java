package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

/** Everything on two legs. The fields are the manners of one kind, set in its constructor. Angles are degrees, lengths model units. */
public abstract class Biped extends Rig {
    protected static final int LEFT = 0;
    protected static final int RIGHT = 1;
    protected static final int[] SIDES = {-1, 1};

    protected final int root = bone("root");
    protected final int hips = bone("hips");
    protected final int waist = bone("waist");
    protected final int chest = bone("chest");
    protected final int neck = bone("neck");
    protected final int head = bone("head");
    protected final int jaw = bone("jaw");
    protected final int[] clav = pair("clav");
    protected final int[] arm = pair("arm");
    protected final int[] fore = pair("fore");
    protected final int[] hand = pair("hand");
    protected final int[] leg = pair("leg");
    protected final int[] shin = pair("shin");
    protected final int[] foot = pair("foot");
    protected final int[][] fingers = {pair("f0"), pair("f1"), pair("f2"), pair("f3")};
    protected final int[][] tips = {pair("g0"), pair("g1"), pair("g2"), pair("g3")};

    // walk
    protected float sway = 1.0F;
    protected float bob = 0.4F;
    protected float hipYaw = 6.0F;
    protected float hipRoll = 3.0F;
    protected float chestYaw = 6.0F;
    protected float chestRoll = 2.0F;
    protected float nod = 1.5F;
    protected float lean = 4.0F;
    protected float armSwing = 18.0F;
    protected float foreSwing = 12.0F;
    /** Sinks onto the dragged leg. */
    protected float limp;
    // run
    protected float runBob = 1.2F;
    protected float runLean = 12.0F;
    protected float runYaw = 9.0F;
    protected float runArm = 34.0F;
    protected float runFore = 40.0F;
    // the rest
    protected float breath = 1.0F;
    /** How much of the shaking the head keeps to itself, 1 holds it perfectly still. */
    protected float steady = 0.75F;
    protected float loose = 0.5F;
    protected float flinch = 5.0F;

    protected final Limb[] arms;

    protected Biped(Skeleton bones, Map<String, Clip> clips, float scale) {
        super(bones, clips, scale);
        arms = new Limb[]{new Limb(bones, "arm_l", "fore_l", "hand_l", false), new Limb(bones, "arm_r", "fore_r", "hand_r", false)};
        if (leg[LEFT] >= 0) {
            legs = new Limb[]{new Limb(bones, "leg_l", "shin_l", "foot_l", true), new Limb(bones, "leg_r", "shin_r", "foot_r", true)};
        }
    }

    protected final int[] pair(String name) {
        return new int[]{bone(name + "_l"), bone(name + "_r")};
    }

    /** The same turn on both sides, given for the right one. */
    protected final void both(int[] bones, float x, float y, float z) {
        pose.turn(bones[RIGHT], x, y, z);
        pose.turn(bones[LEFT], x, -y, -z);
    }

    /** Closes the hands, one is a fist. */
    protected final void grip(int side, float by) {
        for (int i = 0; i < 4; i++) {
            pose.turn(fingers[i][side], 0.0F, 0.0F, -SIDES[side] * by * 52.0F);
            pose.turn(tips[i][side], 0.0F, 0.0F, -SIDES[side] * by * 56.0F);
        }
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        if (cue.hurts != motion.hurts) {
            motion.hurts = cue.hurts;
            motion.flinchSide = -motion.flinchSide;
            motion.flinch.push(flinch * 0.55F);
        }
        if (cue.strikes != motion.strikes) {
            motion.strikes = cue.strikes;
            if (!cue.dead) {
                strike(motion, (motion.strikes & 1) == 0);
            }
        }
    }

    /** A blow lands the moment the mob swings, so the clip has to be at its peak after two or three ticks. */
    protected void strike(Motion motion, boolean right) {
        motion.stop(right ? "hit_l" : "hit_r");
        motion.play(right ? "hit_r" : "hit_l");
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        breathe(time, breath * (1.0F - 0.5F * motion.going(partial)));
        walk(motion, partial);
        float air = motion.air(partial);
        if (air > 0.0F) {
            fall(motion, air, time);
        }
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        look(cue.lookYaw, cue.lookPitch);
        swing(motion, partial);
        flinch(motion, partial);
    }

    @Override
    protected void place(Motion motion, Cue cue, float partial, float held) {
        super.place(motion, cue, partial, held);
        if (hold.hands > 0.0F) {
            for (int s = 0; s < 2; s++) {
                arms[s].solve(pose, hold.reach[s * 3], hold.reach[s * 3 + 1], hold.reach[s * 3 + 2], null, hold.hands);
            }
        }
    }

    protected void breathe(float t, float by) {
        float in = sin(t * 1.8F) * by;
        float late = sin(t * 1.8F - 0.7F) * by;
        pose.turn(waist, 0.7F * in, 0.0F, 0.5F * sin(t * 0.6F) * by);
        pose.turn(chest, -1.6F * in, 1.2F * sin(t * 0.43F) * by, 0.0F);
        pose.turn(neck, late, 0.0F, 0.0F);
        pose.turn(head, 1.6F * sin(t * 0.9F) * by + late, (5.0F * sin(t * 0.47F) + 2.4F * sin(t * 1.3F)) * by, 2.4F * sin(t * 0.38F) * by);
        pose.turn(jaw, (2.4F + 2.6F * sin(t * 1.8F - 1.0F)) * by, 0.0F, 0.0F);
        for (int s = 0; s < 2; s++) {
            int m = -SIDES[s];
            pose.turn(clav[s], 0.0F, 0.0F, m * -0.8F * in);
            pose.turn(arm[s], 1.6F * sin(t * 1.8F - 0.5F + m * 0.5F) * by, 0.0F, m * -0.9F * in);
            pose.turn(fore[s], -2.2F * sin(t * 1.8F - 1.0F + m * 0.6F) * by, 0.0F, 0.0F);
            pose.turn(hand[s], 2.0F * sin(t * 1.1F + m) * by, 0.0F, 0.0F);
            for (int i = 0; i < 4; i++) {
                pose.turn(fingers[i][s], 0.0F, 0.0F, m * 5.0F * sin(t * 1.4F + i * 0.55F + m) * by);
                pose.turn(tips[i][s], 0.0F, 0.0F, m * 6.0F * sin(t * 1.4F + i * 0.55F + m - 0.6F) * by);
            }
        }
    }

    protected void walk(Motion motion, float partial) {
        float going = motion.going(partial);
        if (going <= 0.0F) {
            return;
        }
        float running = motion.running(partial);
        float slow = going * (1.0F - running);
        float fast = going * running;
        float phase = motion.phase(partial);
        float held = motion.grip(partial);
        float middle = TURN * (phase - held * 0.5F);
        // 1 over the left foot and -1 over the right one, twice is 1 while one leg passes the other, reach is 1 with the left leg in front
        float over = cos(middle) * (1.0F - 2.0F * Math.abs(stride.beat(RIGHT, running) - stride.beat(LEFT, running) - 0.5F));
        float twice = cos(middle * 2.0F);
        // on all fours both feet push together, so the hips cannot follow a single one
        float apart = 1.0F - 2.0F * Math.abs(stride.beat(RIGHT, running) - stride.beat(LEFT, running) - 0.5F);
        float reach = cos(TURN * phase) * apart;
        float late = cos(TURN * phase - 0.45F) * apart;
        float yaw = reach * (hipYaw * slow + runYaw * fast);
        float turned = -late * chestYaw * going * (1.0F + 0.6F * running);
        float roll = -over * hipRoll * going;
        float ribs = over * chestRoll * going;
        float tip = lean * slow + runLean * fast;
        float weak = Math.max(0.0F, -over) * limp * slow;
        float dip = legs[0].dip(motion.cycle(partial) * held * 0.5F) / Math.max(0.6F, 0.5F - 0.5F * cos(TURN * held)) * (0.5F - 0.5F * twice) * going;
        pose.shift(hips, -over * sway * (slow + 0.35F * fast), twice * (bob * slow - runBob * fast) - weak - dip, 0.0F);
        pose.turn(hips, tip * 0.3F, yaw, roll);
        pose.turn(waist, tip * 0.4F + weak * 1.6F, -yaw * 0.5F, -roll * 0.6F - weak * 1.4F);
        pose.turn(chest, tip * 0.5F + nod * twice * going, turned - yaw * 0.5F, ribs - roll * 0.4F);
        pose.turn(neck, -tip * 0.5F - nod * 0.4F * twice * going, -turned * steady * 0.5F, -ribs * steady * 0.5F + weak * 0.8F);
        pose.turn(head, -tip * 0.6F - nod * 0.4F * twice * going, -turned * steady * 0.5F, -ribs * steady * 0.5F + weak * 0.8F);
        pose.turn(jaw, 2.0F * twice * going, 0.0F, 0.0F);
        arms(motion, slow, fast, phase, twice);
        float bank = Ease.clamp(-motion.turning(partial) * motion.speed(partial) * 7.0F, -9.0F, 9.0F);
        pose.turn(waist, 0.0F, 0.0F, bank * 0.6F);
        pose.turn(chest, 0.0F, 0.0F, bank * 0.4F);
    }

    /** Arms go against the legs, a little late. */
    protected void arms(Motion motion, float slow, float fast, float phase, float twice) {
        for (int s = 0; s < 2; s++) {
            float ahead = SIDES[s] * cos(TURN * phase - 0.5F);
            float after = SIDES[s] * cos(TURN * phase - 1.1F);
            pose.turn(arm[s], -ahead * (armSwing * slow + runArm * fast), 0.0F, SIDES[s] * (1.5F * twice * slow + 4.0F * fast));
            pose.turn(fore[s], -(0.5F + 0.5F * after) * (foreSwing * slow + 18.0F * fast) - runFore * fast, 0.0F, 0.0F);
            pose.turn(hand[s], after * 7.0F * (slow + fast), 0.0F, 0.0F);
            pose.turn(clav[s], 0.0F, SIDES[s] * -ahead * 3.0F * (slow + fast), 0.0F);
        }
    }

    protected void fall(Motion motion, float by, float time) {
        float down = Ease.clamp(-motion.rising() * 1.4F, -0.4F, 1.0F) * by;
        both(arm, -26.0F * by, 0.0F, 24.0F * by + 22.0F * down);
        both(fore, -18.0F * by, 0.0F, 0.0F);
        pose.turn(arm[LEFT], 12.0F * sin(time * 11.0F) * by, 0.0F, 0.0F);
        pose.turn(arm[RIGHT], 12.0F * sin(time * 11.0F + 2.4F) * by, 0.0F, 0.0F);
        pose.turn(leg[LEFT], -26.0F * by, 0.0F, 0.0F);
        pose.turn(shin[LEFT], 34.0F * by, 0.0F, 0.0F);
        pose.turn(leg[RIGHT], -6.0F * by, 0.0F, 0.0F);
        pose.turn(shin[RIGHT], 26.0F * by, 0.0F, 0.0F);
        both(foot, 22.0F * by, 0.0F, 0.0F);
        pose.turn(chest, -5.0F * by, 0.0F, 0.0F);
        pose.turn(head, 10.0F * down, 0.0F, 0.0F);
    }

    protected void look(float yaw, float pitch) {
        float wide = Ease.clamp(yaw, -80.0F, 80.0F);
        pose.turn(chest, 0.0F, wide * 0.16F, 0.0F);
        pose.turn(neck, pitch * 0.3F, wide * 0.32F, 0.0F);
        pose.turn(head, pitch * 0.55F, wide * 0.46F, wide * -0.04F);
    }

    /** What the body does on its own when it speeds up, stops, turns or lands. */
    protected void swing(Motion motion, float partial) {
        float ahead = motion.spring(Motion.AHEAD, Motion.MIDDLE, partial);
        float side = motion.spring(Motion.SIDE, Motion.MIDDLE, partial);
        float twist = motion.spring(Motion.TWIST, Motion.TIGHT, partial);
        float thud = motion.thud.at(partial);
        pose.turn(chest, -ahead * 0.22F + thud * 1.6F, twist * 0.2F, side * 0.15F);
        pose.turn(head, ahead * 0.2F + thud * 1.2F, twist * -0.25F, side * -0.1F);
        pose.shift(hips, 0.0F, -thud * 0.09F * legs[0].reach / 2.0F, 0.0F);
        for (int s = 0; s < 2; s++) {
            pose.turn(arm[s], ahead * loose - thud * 2.0F, twist * loose * 0.6F, -side * loose + SIDES[s] * thud * 1.4F);
            pose.turn(fore[s], Math.min(0.0F, ahead * loose * 0.8F) - thud, 0.0F, 0.0F);
        }
    }

    protected void flinch(Motion motion, float partial) {
        float back = motion.flinch.at(partial);
        if (back == 0.0F) {
            return;
        }
        float side = back * motion.flinchSide;
        pose.turn(waist, -back * 0.6F, side * 0.5F, 0.0F);
        pose.turn(chest, -back, side * 1.4F, side * 0.4F);
        pose.turn(neck, -back * 0.6F, side * -0.6F, 0.0F);
        pose.turn(head, -back * 1.2F, side * -1.1F, side * 0.9F);
        pose.turn(jaw, Math.abs(back) * 1.4F, 0.0F, 0.0F);
        for (int s = 0; s < 2; s++) {
            pose.turn(arm[s], back * 1.2F, 0.0F, SIDES[s] * Math.abs(back) * 1.1F);
            pose.turn(fore[s], -Math.abs(back) * 1.6F, 0.0F, 0.0F);
        }
        pose.shift(hips, 0.0F, 0.0F, -back * 0.05F * legs[0].reach / 6.0F);
    }

    protected static float sin(float value) {
        return (float) Math.sin(value);
    }

    protected static float cos(float value) {
        return (float) Math.cos(value);
    }
}
