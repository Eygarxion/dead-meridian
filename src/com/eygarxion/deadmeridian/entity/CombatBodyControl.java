package com.eygarxion.deadmeridian.entity;

import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.control.BodyRotationControl;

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
