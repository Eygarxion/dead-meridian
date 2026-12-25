package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Many corpses in one skin. Only the big arms and one head listen to it, the others do what they like. */
public final class AbominationRig extends Biped {
    private final int belly = bone("belly");
    private final int[] heads = {bone("head2"), bone("head3"), bone("head4"), bone("head5"), bone("head6")};
    private final int[] jaws = {bone("jaw2"), bone("jaw3"), bone("jaw4"), bone("jaw5")};
    private final int[][] grabs = new int[5][];
    private final Vector3f other = new Vector3f();

    AbominationRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.82F);
        for (int i = 0; i < 5; i++) {
            String name = "grab" + (i + 1);
            grabs[i] = new int[]{bone(name + "_u"), bone(name + "_f"), bone(name + "_h")};
        }
        stride.ground(31.0F, 44.0F).speed(0.12F, 0.3F).grip(0.66F, 0.5F).lift(3.4F, 6.0F).ankle(28.0F, 12.0F).settle(10.0F);
        sway = 3.0F;
        hipRoll = 5.0F;
        chestRoll = 5.0F;
        bob = 0.0F;
        armSwing = 20.0F;
        flinch = 1.8F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.act(cue.dead ? 0 : cue.action, "", "slam", "grab", "rip", "roar", "quake");
        motion.hold("death", cue.dead);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float going = motion.going(partial);
        float bite = motion.weight("grab", partial) * Ease.window(motion.time("grab", partial), 4.0F, 9.0F, 33.0F, 37.0F);
        float roar = motion.weight("roar", partial) * Ease.window(motion.time("roar", partial), 4.0F, 10.0F, 25.0F, 32.0F)
                + motion.weight("quake", partial) * Ease.window(motion.time("quake", partial), 6.0F, 14.0F, 24.0F, 32.0F) * 0.8F
                + motion.weight("rip", partial) * Ease.window(motion.time("rip", partial), 14.0F, 20.0F, 32.0F, 38.0F) * 0.5F;
        float gone = 1.0F - Ease.ramp(motion.time("death", partial), 24.0F, 44.0F) * motion.weight("death", partial);
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float side = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        float bounce = motion.spring(Motion.UP, Motion.MIDDLE, partial);
        float hurt = motion.flinch.at(partial);
        for (int i = 0; i < 5; i++) {
            float t = time * gone + i * 1.7F;
            float wild = 1.0F + roar * 0.8F;
            pose.turn(heads[i], (3.0F * sin(t * 1.1F) + 1.4F * sin(t * 2.7F)) * wild + bounce * 1.2F - ahead * 0.4F + bite * 16.0F - roar * 14.0F - hurt * 2.0F,
                    7.0F * sin(t * 0.6F) * wild + side * 0.3F, 3.0F * sin(t * 0.8F) - side * 0.5F);
            if (i < 4) {
                float chew = Math.max(0.0F, sin(time * 15.0F + i * 2.1F));
                pose.turn(jaws[i], 4.0F + 5.0F * sin(t * 2.1F) + bounce + roar * (26.0F + 5.0F * sin(time * 48.0F + i)) + bite * (chew * 34.0F - 8.0F) + Math.abs(hurt) * 5.0F, 0.0F, 0.0F);
            }
            pose.turn(grabs[i][0], 5.0F * sin(t * 0.9F) * wild + ahead * 0.8F, 3.0F * sin(t * 0.7F), 4.0F * sin(t * 0.8F) * wild - side * 0.9F);
            pose.turn(grabs[i][1], (6.0F * sin(t * 1.1F) - 5.0F * going) * wild + ahead * 0.6F, 0.0F, 4.0F * sin(t));
            pose.turn(grabs[i][2], 8.0F * sin(t * 1.4F) * wild, 0.0F, 6.0F * sin(t * 1.9F) * wild);
        }
        if (bite > 0.0F) {
            pose.turn(jaw, bite * (Math.max(0.0F, sin(time * 15.0F + 4.0F)) * 30.0F - 6.0F), 0.0F, 0.0F);
            pose.turn(head, bite * 6.0F * sin(time * 7.5F), 0.0F, bite * 7.0F * sin(time * 6.1F));
            // the small arms at the front tear at whatever the big ones hold
            for (int i = 3; i < 5; i++) {
                pose.turn(grabs[i][0], -52.0F * bite, 0.0F, 0.0F);
                pose.turn(grabs[i][1], (-18.0F + 24.0F * sin(time * 13.0F + i * 2.0F)) * bite, 0.0F, 0.0F);
            }
        }
        if (roar > 0.0F) {
            pose.turn(head, 1.5F * sin(time * 46.0F) * roar, 1.8F * sin(time * 39.0F) * roar, 0.0F);
            pose.turn(jaw, 5.0F * sin(time * 52.0F) * roar, 0.0F, 0.0F);
        }
        float full = 1.0F + 0.012F * sin(time * 1.8F) + bounce * 0.006F;
        pose.scale(belly, full, 1.0F - bounce * 0.004F, full);
    }

    /** Between the hands, where a torn out block is carried. In model space. */
    public Vector3f load(Vector3f into) {
        pose.world(hand[LEFT]).getTranslation(into);
        return into.add(pose.world(hand[RIGHT]).getTranslation(other)).mul(0.5F);
    }

    /** The way the chest leans, which the block follows. */
    public Quaternionf tilt(Quaternionf into) {
        return pose.world(chest).getNormalizedRotation(into);
    }
}
