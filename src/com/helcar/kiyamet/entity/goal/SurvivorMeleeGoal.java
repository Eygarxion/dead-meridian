package com.helcar.kiyamet.entity.goal;

import com.helcar.kiyamet.entity.Survivor;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;


public class SurvivorMeleeGoal extends MeleeAttackGoal {
    private final Survivor survivor;

    public SurvivorMeleeGoal(Survivor survivor) {
        super(survivor, 1.15, true);
        this.survivor = survivor;
    }

    @Override
    public boolean canUse() {
        return survivor.free() && survivor.style() == Survivor.MELEE && super.canUse();
    }

    @Override
    public boolean canContinueToUse() {
        return survivor.free() && survivor.style() == Survivor.MELEE && super.canContinueToUse();
    }
}
