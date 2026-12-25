package com.eygarxion.deadmeridian.entity;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;

/**
 * The vanilla one remembers where it was going after {@code stop()} and keeps pushing the mob there. Something that has just crouched
 * for a leap was turned back towards its last path that way, in the crouch and all through the air.
 */
public class ClimbNavigation extends WallClimberNavigation {
    private boolean halted;

    public ClimbNavigation(Mob mob, Level level) {
        super(mob, level);
    }

    @Override
    public void stop() {
        super.stop();
        halted = true;
    }

    @Override
    public boolean moveTo(Path path, double speed) {
        halted = false;
        return super.moveTo(path, speed);
    }

    @Override
    public boolean moveTo(Entity target, double speed) {
        halted = false;
        return super.moveTo(target, speed);
    }

    /** Giving up on a path is not the same as being told to stop: that is when it goes straight for the wall. */
    @Override
    protected void doStuckDetection(Vec3 position) {
        boolean told = halted;
        super.doStuckDetection(position);
        halted = told;
    }

    @Override
    public void tick() {
        if (!halted) {
            super.tick();
        }
    }
}
