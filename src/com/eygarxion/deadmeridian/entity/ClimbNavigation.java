package com.eygarxion.deadmeridian.entity;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;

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
