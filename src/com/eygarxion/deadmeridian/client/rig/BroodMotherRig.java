package com.eygarxion.deadmeridian.client.rig;

import java.util.Map;

public final class BroodMotherRig extends Biped {
    private final int belly = bone("belly");
    private final int sacs = bone("sacs");
    private final int[] sac = new int[14];
    private final int frontSkirt = bone("skirt_f");
    private final int backSkirt = bone("skirt_b");

    BroodMotherRig(Skeleton bones, Map<String, Clip> clips) {
        super(bones, clips, 0.85F);
        for (int i = 0; i < sac.length; i++) {
            sac[i] = bone("sac" + i);
        }
        stride.ground(23.0F, 28.0F).speed(0.07F, 0.2F).grip(0.7F, 0.62F).lift(2.2F, 3.0F).ankle(18.0F, 8.0F).settle(12.0F);
        sway = 3.4F;
        hipRoll = 5.0F;
        chestRoll = 6.0F;
        bob = 0.0F;
        armSwing = 14.0F;
        flinch = 1.4F;
        loose = 0.4F;
    }

    @Override
    protected void act(Motion motion, Cue cue) {
        super.act(motion, cue);
        motion.act(cue.dead ? 0 : cue.action, "", "birth", "spit", "slam");
        motion.hold("death", cue.dead);
    }

    @Override
    protected void finish(Motion motion, Cue cue, float partial, float time) {
        super.finish(motion, cue, partial, time);
        float going = motion.going(partial);
        float bounce = motion.spring(Motion.UP, Motion.MIDDLE, partial);
        float side = motion.spring(Motion.SIDE, Motion.MIDDLE, partial);
        float slow = motion.spring(Motion.SIDE, Motion.SOFT, partial);
        float ahead = motion.spring(Motion.AHEAD, Motion.SOFT, partial);
        float hurt = motion.flinch.at(partial);
        float at = motion.time("birth", partial);
        float labour = motion.weight("birth", partial);
        float swell = labour * Ease.window(at, 0.0F, 16.0F, 17.0F, 19.5F);
        float spent = labour * Ease.window(at, 17.0F, 19.5F, 22.0F, 30.0F);
        float dead = motion.weight("death", partial) * Ease.ramp(motion.time("death", partial), 20.0F, 34.0F);
        float quake = sin(time * 44.0F) * swell;
        for (int i = 0; i < sac.length; i++) {
            float life = 0.024F * sin(time * 1.9F + i * 1.1F) + swell * (0.2F + 0.05F * sin(time * 17.0F + i * 1.9F)) - spent * 0.22F - dead * 0.24F;
            float squeeze = bounce * 0.007F * (1.0F + i % 3 * 0.4F) + Math.abs(hurt) * 0.01F;
            pose.scale(sac[i], 1.0F + life + squeeze * 0.5F, 1.0F + life - squeeze, 1.0F + life + squeeze * 0.5F);
            pose.turn(sac[i], bounce * 0.5F - ahead * 0.2F, 0.0F, -side * (0.3F + i % 4 * 0.12F));
        }
        pose.turn(sacs, bounce * 0.4F - ahead * 0.15F + quake * 0.7F, 0.0F, -slow * 0.35F + quake);
        float breath = 0.012F * sin(time * 1.8F);
        pose.scale(belly, 1.0F + breath + swell * 0.07F - spent * 0.05F, 1.0F + breath - bounce * 0.006F, 1.0F + breath + swell * 0.09F - spent * 0.06F);
        pose.turn(belly, bounce * 0.6F, 0.0F, -side * 0.6F + quake * 1.4F);
        pose.shift(belly, 0.0F, bounce * 0.08F, 0.0F);
        // the skirt stays out of the way of the knees
        float step = cos(TURN * motion.phase(partial)) * going;
        pose.turn(frontSkirt, -7.0F * going - 3.0F * Math.abs(step) + ahead * 0.5F, 0.0F, -side * 0.5F);
        pose.turn(backSkirt, 5.0F * going + 3.0F * Math.abs(step) + ahead * 0.5F, 0.0F, -side * 0.5F);
        if (labour > 0.0F) {
            float scream = labour * Ease.window(at, 14.0F, 18.0F, 22.0F, 27.0F);
            pose.turn(jaw, 5.0F * sin(time * 55.0F) * scream, 0.0F, 0.0F);
            pose.turn(head, quake * 1.2F, 4.0F * sin(time * 37.0F) * scream, 0.0F);
            pose.turn(chest, 0.0F, 0.0F, quake * 0.7F);
        }
    }

    @Override
    public float glow(Motion motion, Cue cue, float partial, float time) {
        float labour = motion.weight("birth", partial) * Ease.window(motion.time("birth", partial), 0.0F, 15.0F, 17.0F, 20.0F);
        return (0.88F + 0.12F * sin(time * 1.9F) + 0.7F * labour) * (1.0F - 0.85F * motion.weight("death", partial) * Ease.ramp(motion.time("death", partial), 14.0F, 40.0F));
    }
}
