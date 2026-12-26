package com.eygarxion.deadmeridian.client.rig;

public final class Stride {
    float walk = 22.0F;
    float run = 34.0F;
    float walkAt = 0.08F;
    float runAt = 0.24F;
    float walkGrip = 0.64F;
    float runGrip = 0.4F;
    float walkLift = 2.0F;
    float runLift = 4.5F;
    float roll = 34.0F;
    float toes = 12.0F;
    float settle = 8.0F;
    float drag;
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
