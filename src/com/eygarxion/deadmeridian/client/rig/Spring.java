package com.eygarxion.deadmeridian.client.rig;

public final class Spring {
    private final float stiffness;
    private final float drag;
    private float speed;
    private float value;
    private float before;

    Spring(float rate, float damping) {
        float turn = (float) (2.0 * Math.PI) * rate / 20.0F;
        stiffness = turn * turn;
        drag = 2.0F * damping * turn;
    }

    void push(float by) {
        speed += by;
    }

    void carry(float by) {
        value += by;
    }

    void tick(float rest) {
        before = value;
        speed += (rest - value) * stiffness - speed * drag;
        value += speed;
    }

    void still() {
        speed = 0.0F;
        value = 0.0F;
        before = 0.0F;
    }

    public float at(float partial) {
        return before + (value - before) * partial;
    }
}
