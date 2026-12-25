package com.eygarxion.deadmeridian.client.rig;

/** What a rig is told about its mob. The first part changes once a tick, the second with every frame. */
public final class Cue {
    public double x;
    public double y;
    public double z;
    public float yaw;
    public boolean ground;
    public int age;
    /** What the mob is doing, in the numbers of its own class. */
    public int action;
    /** Something the mob is or is not at the moment: climbing, listening, behind its shield. */
    public boolean flag;
    /** Being looked at does not suit it. */
    public boolean shy;
    /** Its tongue is out. */
    public boolean reach;
    public boolean angry;
    /** Counts up with every blow the mob strikes, and with every blow it takes. */
    public int strikes;
    public int hurts;
    public boolean dead;

    public double drawnX;
    public double drawnY;
    public double drawnZ;
    public float drawnYaw;
    public float lookYaw;
    public float lookPitch;
    /** Of the whole mob, on top of what its rig is made for. */
    public float size = 1.0F;
    /** How far somebody else has it off its feet, from 0 to 1. It takes no steps of its own then. */
    public float tipped;
    /** Share of health left. */
    public float health = 1.0F;
}
