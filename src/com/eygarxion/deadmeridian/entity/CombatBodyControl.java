package com.eygarxion.deadmeridian.entity;

import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.control.BodyRotationControl;

/**
 * Turns the body with the head in a fight. The vanilla control lets a standing mob keep its body up to 75 degrees off for half a second,
 * so it crouched, leapt and struck sideways.
 */
class CombatBodyControl extends BodyRotationControl {
    private static final float LOOSE = 20.0F;

    private final DeadMeridianZombie mob;

    CombatBodyControl(DeadMeridianZombie mob) {
        super(mob);
        this.mob = mob;
    }

    @Override
    public void clientTick() {
        boolean focused = mob.focused();
        double x = mob.getX() - mob.xo;
        double z = mob.getZ() - mob.zo;
        if (!focused && (!mob.isAggressive() || x * x + z * z > 2.5E-7)) {
            super.clientTick();
        } else if (focused || Mth.degreesDifferenceAbs(mob.yBodyRot, mob.yHeadRot) > LOOSE) {
            mob.yBodyRot = Mth.approachDegrees(mob.yBodyRot, mob.yHeadRot, focused ? 32.0F : 14.0F);
        }
    }
}
