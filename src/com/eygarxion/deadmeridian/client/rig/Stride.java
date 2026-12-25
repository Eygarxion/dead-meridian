package com.eygarxion.deadmeridian.client.rig;

/** How a pair of legs walks and runs. Lengths are model units, speeds blocks per tick, angles degrees. */
public final class Stride {
    /** Ground covered by two steps. */
    float walk = 22.0F;
    float run = 34.0F;
    float walkAt = 0.08F;
    float runAt = 0.24F;
    /** Share of a cycle a foot spends on the ground. Below a half both feet are in the air for a moment. */
    float walkGrip = 0.64F;
    float runGrip = 0.4F;
    float walkLift = 2.0F;
    float runLift = 4.5F;
    /** How far the heel comes up before the foot leaves, and the toes before it lands. */
    float roll = 34.0F;
    float toes = 12.0F;
    /** Ticks a single step takes when the mob only turns or comes to a stop. */
    float settle = 8.0F;
    /** From 0 to 1, how much the right foot is dragged along. */
    float drag;
    /** When each foot touches down in the cycle, walking and running. Hands come after the feet when a mob runs on all fours. */
    float[] walkBeat = {0.0F, 0.5F, 0.5F, 0.0F};
    float[] runBeat = {0.0F, 0.5F, 0.5F, 0.0F};

    Stride ground(float walk, float run) {
        this.walk = walk;
        this.run = run;
        return this;
    }

    Stride speed(float walkAt, float runAt) {
        this.walkAt = walkAt;
        this.runAt = runAt;
        return this;
    }

    Stride grip(float walkGrip, float runGrip) {
        this.walkGrip = walkGrip;
        this.runGrip = runGrip;
        return this;
    }

    Stride lift(float walkLift, float runLift) {
        this.walkLift = walkLift;
        this.runLift = runLift;
        return this;
    }

    Stride ankle(float roll, float toes) {
        this.roll = roll;
        this.toes = toes;
        return this;
    }

    Stride settle(float ticks) {
        settle = ticks;
        return this;
    }

    Stride gallop(float leftFoot, float rightFoot, float leftHand, float rightHand) {
        runBeat = new float[]{leftFoot, rightFoot, leftHand, rightHand};
        return this;
    }

    float beat(int foot, float running) {
        return Ease.lerp(running, walkBeat[foot], runBeat[foot]);
    }

    Stride drag(float share) {
        drag = share;
        return this;
    }
}
