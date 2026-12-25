package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;
import org.joml.Quaternionf;

public final class BulwarkRig extends Biped {
    private static final int GUARD = 0;
    private static final int CHARGE = 1;
    private static final int STUN = 2;

    private final int shield = bone("shield");
    private final int visor = bone("visor");
    private final Rig.Footing grip = new Rig.Footing();
    private final Quaternionf turn = new Quaternionf();
    private float guard;

    BulwarkRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.88F);
        stride.ground(32.0F, 80.0F).speed(0.11F, 0.5F).grip(0.68F, 0.3F).lift(3.2F, 9.0F).ankle(24.0F, 16.0F).settle(10.0F);
        sway = 2.0F;
        bob = 0.0F;
        armSwing = 14.0F;
        runLean = 20.0F;
        flinch = 1.4F;
        loose = 0.35F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.act(cue.dead ? 0 : cue.action, "", "charge", "stun", "punch", "bash", "lift", "roar");
        motion.hold("death", cue.dead);
        boolean shut = !cue.dead && (cue.flag || cue.action == CHARGE) && cue.action != STUN;
        motion.ease(GUARD, shut ? 1.0F : 0.0F, 0.2F, 0.12F);
    }

    @Override
    protected void arms(Motion motion, float slow, float fast, float phase, float twice) {
        super.arms(motion, slow, fast, phase, twice);
        // the shield is too heavy to swing along
        pose.hush(arm[RIGHT], 0.35F);
        pose.hush(fore[RIGHT], 0.3F);
    }

    @Override
    protected void live(Motion motion, Cue cue, float partial, float time) {
        super.live(motion, cue, partial, time);
        guard = Ease.smooth(motion.extra(GUARD, partial));
        pose.shift(hips, 0.0F, -3.0F * guard, 0.0F);
        pose.turn(waist, 3.0F * guard, 0.0F, 0.0F);
        pose.turn(chest, 7.0F * guard, -10.0F * guard, 0.0F);
        pose.turn(head, -5.0F * guard, 8.0F * guard, 0.0F);
        pose.turn(arm[LEFT], 14.0F * guard, 0.0F, -6.0F * guard);
        pose.turn(fore[LEFT], -44.0F * guard, 0.0F, 0.0F);
        super.grip(LEFT, 0.7F * guard);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        pose.takeShift(hand[RIGHT], grip);
        float bounce = motion.spring(Motion.UP, Motion.TIGHT, partial);
        pose.turn(visor, bounce * 0.4F + Math.abs(motion.flinch.at(partial)) * 2.0F, 0.0F, 0.0F);
        float roar = motion.weight("roar", partial) * Ease.window(motion.time("roar", partial), 6.0F, 10.0F, 24.0F, 30.0F);
        if (roar > 0.0F) {
            pose.turn(head, 1.4F * sin(time * 50.0F) * roar, 1.6F * sin(time * 41.0F) * roar, 0.0F);
            pose.turn(chest, 0.0F, 0.0F, 0.8F * sin(time * 47.0F) * roar);
            pose.turn(jaw, 4.0F * sin(time * 56.0F) * roar, 0.0F, 0.0F);
        }
        float dizzy = motion.weight("stun", partial) * Ease.window(motion.time("stun", partial), 8.0F, 14.0F, 38.0F, 48.0F);
        if (dizzy > 0.0F) {
            pose.turn(waist, 3.0F * sin(time * 3.4F) * dizzy, 0.0F, 7.0F * cos(time * 3.4F) * dizzy);
            pose.turn(head, 9.0F * sin(time * 3.4F + 0.8F) * dizzy, 0.0F, 12.0F * cos(time * 3.4F + 0.8F) * dizzy);
        }
    }

    @Override
    protected void place(Motion motion, Cue cue, float partial, float held) {
        super.place(motion, cue, partial, held);
        float bash = motion.weight("bash", partial);
        float shut = Math.max(guard, bash);
        if (shut <= 0.0F) {
            return;
        }
        // held in front of the body: the arm finds its own way behind the plate
        arms[RIGHT].solve(pose, 7.0F + grip.stepX, 37.0F + grip.stepY + pose.world(hips).m31() - 28.0F, -21.0F + grip.stepZ, turn.rotationY(0.5F), shut);
        float step = cos(TURN * motion.phase(partial)) * motion.going(partial);
        pose.place(shield);
        pose.face(shield, turn.rotationY((float) Math.toRadians(82.0F + 4.0F * step)).rotateZ((float) Math.toRadians(-5.0F - pose.footPitch(shield))), shut);
    }
}
