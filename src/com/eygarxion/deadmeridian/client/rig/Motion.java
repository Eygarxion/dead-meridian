package com.eygarxion.deadmeridian.client.rig;

import java.util.LinkedHashMap;
import java.util.Map;

/** What the body of one mob remembers from tick to tick: where its feet stand, how its loose parts swing, which movements are running. */
public final class Motion {
    /** Height of the floor near a point. */
    public interface Ground {
        double height(double x, double y, double z);
    }

    /** One clip on its way through. */
    static final class Run {
        final Clip clip;
        boolean on;
        float time;
        float timeO;
        float weight;
        float weightO;

        Run(Clip clip) {
            this.clip = clip;
        }

        void tick() {
            timeO = time;
            weightO = weight;
            if (!on && weight <= 0.0F) {
                return;
            }
            time++;
            if (clip.loop && time >= clip.length) {
                time -= clip.length;
                timeO = time - 1.0F;
            }
            if (on && !clip.loop && !clip.hold && time >= clip.length - clip.out) {
                on = false;
            }
            weight = Ease.clamp(weight + (on ? 1.0F / Math.max(1.0F, clip.in) : -1.0F / Math.max(1.0F, clip.out)), 0.0F, 1.0F);
        }
    }

    /** A foot on the ground stays where it is in the world until its turn to step comes. */
    static final class Foot {
        final float homeX;
        final float homeZ;
        /** A mob may stand with one foot ahead, but it walks with both the same. */
        final float walkZ;
        double x;
        double y;
        double z;
        float yaw;
        double tx;
        double ty;
        double tz;
        float tyaw;
        double txO;
        double tyO;
        double tzO;
        /** From 0 when it leaves the ground to 1 when it is back, or {@link #PLANTED}. */
        float swing = PLANTED;
        float swingO = PLANTED;
        float roll;
        float height;
        boolean ready;

        Foot(float homeX, float homeZ, float walkZ) {
            this.homeX = homeX;
            this.homeZ = homeZ;
            this.walkZ = walkZ;
        }
    }

    static final float PLANTED = -9.0F;
    static final int AHEAD = 0;
    static final int SIDE = 1;
    static final int UP = 2;
    static final int TWIST = 3;
    static final int SOFT = 0;
    static final int MIDDLE = 1;
    static final int TIGHT = 2;

    public final float seed;
    final Foot[] feet;
    final Spring[][] springs = new Spring[4][3];
    final Spring flinch = new Spring(2.4F, 0.42F);
    final Spring thud = new Spring(1.9F, 0.55F);
    final Map<String, Run> runs = new LinkedHashMap<>();
    /** Free for the rig that owns the mob, moved by {@link #ease}. */
    final float[] extra = new float[8];
    final float[] extraO = new float[8];
    int flinchSide = 1;
    int hurts;
    int action;
    int strikes;

    private boolean placed;
    private double x;
    private double y;
    private double z;
    private float yaw;
    private double vx;
    private double vz;
    private float ahead;
    private float aheadO;
    private float side;
    private float sideO;
    private float fall;
    private float speed;
    private float speedO;
    private float going;
    private float goingO;
    private float running;
    private float runningO;
    private float phase;
    private float advance;
    private float cycle = 1.0F;
    private float cycleO = 1.0F;
    private float grip = 0.6F;
    private float gripO = 0.6F;
    private float air;
    private float airO;
    private float sink;
    private float sinkO;
    private double floor;
    private int airTicks;
    private int stillTicks;
    private float turnRate;
    private float turnRateO;

    Motion(int id, Limb[] legs, Map<String, Clip> clips) {
        seed = id * 0.618034F % 1.0F * 100.0F;
        feet = new Foot[legs.length];
        for (int i = 0; i < legs.length; i++) {
            feet[i] = new Foot(legs[i].home.x, legs[i].home.z, (legs[i].home.z + legs[i ^ 1].home.z) * 0.5F);
        }
        float[] rates = {1.15F, 2.1F, 3.4F};
        for (Spring[] row : springs) {
            for (int i = 0; i < 3; i++) {
                row[i] = new Spring(rates[i], 0.28F + 0.08F * i);
            }
        }
        clips.forEach((name, clip) -> runs.put(name, new Run(clip)));
        phase = seed % 1.0F;
    }

    // ---- movements

    public void play(String clip) {
        Run run = runs.get(clip);
        if (run == null) {
            return;
        }
        run.on = true;
        run.time = 0.0F;
        run.timeO = 0.0F;
    }

    public void stop(String clip) {
        Run run = runs.get(clip);
        if (run != null) {
            run.on = false;
        }
    }

    /** Keeps a clip running for as long as the reason for it holds. */
    public void hold(String clip, boolean wanted) {
        Run run = runs.get(clip);
        if (!wanted) {
            stop(clip);
        } else if (run != null && !run.on) {
            play(clip);
        }
    }

    /** Follows the action of a mob: a change ends the old clip and starts the one that belongs to the new action. An empty name stands for none. */
    boolean act(int now, String... clips) {
        if (now == action) {
            return false;
        }
        String old = action < clips.length ? clips[action] : "";
        action = now;
        if (!old.isEmpty()) {
            stop(old);
        }
        String next = now < clips.length ? clips[now] : "";
        if (!next.isEmpty()) {
            play(next);
        }
        return true;
    }

    public float weight(String clip, float partial) {
        Run run = runs.get(clip);
        return run == null ? 0.0F : Ease.lerp(partial, run.weightO, run.weight);
    }

    public float time(String clip, float partial) {
        Run run = runs.get(clip);
        return run == null ? 0.0F : Ease.lerp(partial, run.timeO, run.time);
    }

    /** Moves one of the free values towards a goal by at most the given step. */
    void ease(int slot, float goal, float up, float down) {
        float value = extra[slot];
        extra[slot] = value < goal ? Math.min(goal, value + up) : Math.max(goal, value - down);
    }

    float extra(int slot, float partial) {
        return Ease.lerp(partial, extraO[slot], extra[slot]);
    }

    // ---- the body

    void begin() {
        System.arraycopy(extra, 0, extraO, 0, extra.length);
    }

    void step(Stride stride, float scale, double nx, double ny, double nz, float nyaw, boolean ground, boolean carried, Ground probe) {
        float unit = scale / 16.0F;
        double dx = nx - x;
        double dy = ny - y;
        double dz = nz - z;
        if (!placed || dx * dx + dz * dz > 4.0 || Math.abs(dy) > 4.0) {
            place(unit, nx, ny, nz, nyaw, probe);
            return;
        }
        if (carried) {
            dx = 0.0;
            dz = 0.0;
        }
        float turn = wrap(nyaw - yaw);
        x = nx;
        y = ny;
        z = nz;
        yaw = nyaw;
        float moved = (float) Math.sqrt(dx * dx + dz * dz);
        vx += (dx - vx) * 0.5;
        vz += (dz - vz) * 0.5;
        speedO = speed;
        speed += (moved - speed) * 0.5F;
        turnRateO = turnRate;
        turnRate += (turn - turnRate) * 0.4F;
        double sin = Math.sin(Math.toRadians(yaw));
        double cos = Math.cos(Math.toRadians(yaw));
        aheadO = ahead;
        sideO = side;
        ahead = (float) (-vx * sin + vz * cos);
        side = (float) (-vx * cos - vz * sin);
        goingO = going;
        going += (Ease.clamp(speed / (stride.walkAt * 0.55F), 0.0F, 1.0F) - going) * 0.3F;
        runningO = running;
        running += (Ease.ramp(speed, stride.walkAt * 1.25F, stride.runAt) - running) * 0.4F;
        airO = air;
        if (ground) {
            if (airTicks > 2) {
                thud.push(Ease.clamp(-fall * 9.0F, 0.0F, 7.0F));
                home(unit, probe);
            }
            airTicks = 0;
        } else {
            airTicks++;
        }
        fall = (float) dy;
        air = Ease.clamp(air + (airTicks > 2 ? 0.34F : -0.5F), 0.0F, 1.0F);
        sinkO = sink;
        if (ground && Math.abs(ny - floor) < 1.6) {
            floor += (ny - floor) * 0.45;
        } else {
            floor = ny;
        }
        sink = (float) (floor - ny) / unit;
        walk(stride, unit, moved, turn, carried, probe);
        swing(turn, dy);
        runs.values().forEach(Run::tick);
    }

    private void place(float unit, double nx, double ny, double nz, float nyaw, Ground probe) {
        placed = true;
        x = nx;
        y = ny;
        z = nz;
        yaw = nyaw;
        floor = ny;
        vx = 0.0;
        vz = 0.0;
        speed = speedO = going = goingO = running = runningO = air = airO = sink = sinkO = turnRate = turnRateO = 0.0F;
        ahead = aheadO = side = sideO = 0.0F;
        advance = 0.0F;
        for (Spring[] row : springs) {
            for (Spring spring : row) {
                spring.still();
            }
        }
        flinch.still();
        thud.still();
        home(unit, probe);
        runs.values().forEach(Run::tick);
    }

    /** Puts both feet under the body at once. */
    private void home(float unit, Ground probe) {
        for (Foot foot : feet) {
            foot.x = homeX(foot, unit);
            foot.z = homeZ(foot, unit);
            foot.y = probe.height(foot.x, y, foot.z);
            foot.yaw = yaw;
            foot.swing = foot.swingO = PLANTED;
            foot.roll = 0.0F;
            foot.ready = true;
        }
    }

    private double homeX(Foot foot, float unit) {
        double sin = Math.sin(Math.toRadians(yaw));
        double cos = Math.cos(Math.toRadians(yaw));
        return x + (-cos * foot.homeX + sin * Ease.lerp(going, foot.homeZ, foot.walkZ)) * unit;
    }

    private double homeZ(Foot foot, float unit) {
        double sin = Math.sin(Math.toRadians(yaw));
        double cos = Math.cos(Math.toRadians(yaw));
        return z + (-sin * foot.homeX - cos * Ease.lerp(going, foot.homeZ, foot.walkZ)) * unit;
    }

    private void walk(Stride stride, float unit, float moved, float turn, boolean carried, Ground probe) {
        cycleO = cycle;
        // past its running speed a mob does not step faster but flies further
        float leaping = (float) Math.sqrt(Math.max(1.0F, speed / stride.runAt));
        cycle = Ease.lerp(running, stride.walk * (0.5F + 0.5F * Math.min(1.0F, speed / stride.walkAt)), stride.run * leaping);
        gripO = grip;
        grip = Ease.lerp(running, stride.walkGrip, stride.runGrip / leaping);
        boolean moving = speed > 0.012F;
        if (moving && stillTicks > 3) {
            // the foot that is further behind goes first
            double back0 = (feet[0].x - x) * vx + (feet[0].z - z) * vz;
            double back1 = (feet[1].x - x) * vx + (feet[1].z - z) * vz;
            phase = fract(grip - 0.02F - (back0 <= back1 ? 0.0F : 0.5F));
            advance = 0.0F;
        }
        stillTicks = moving ? 0 : stillTicks + 1;
        advance = moving ? Math.min(moved / (cycle * unit), 0.3F) : 0.0F;
        phase = fract(phase + advance);
        if (airTicks > 2 || carried) {
            home(unit, probe);
            return;
        }
        double length = Math.max(1.0E-4, Math.sqrt(vx * vx + vz * vz));
        for (int i = 0; i < feet.length; i++) {
            Foot foot = feet[i];
            float local = local(stride, i, 1.0F);
            double hx = homeX(foot, unit);
            double hz = homeZ(foot, unit);
            foot.txO = foot.tx;
            foot.tyO = foot.ty;
            foot.tzO = foot.tz;
            foot.swingO = foot.swing;
            if (foot.swing >= 1.0F) {
                foot.x = foot.tx;
                foot.y = foot.ty;
                foot.z = foot.tz;
                foot.yaw = foot.tyaw;
                foot.swing = foot.swingO = PLANTED;
            }
            if (local < grip) {
                foot.ready = true;
            }
            float step = Math.max(moving ? advance / (1.0F - grip) : 0.0F, 1.0F / stride.settle);
            if (foot.swing == PLANTED) {
                double off = Math.hypot(foot.x - hx, foot.z - hz) / unit;
                Foot other = feet[i ^ 1];
                boolean free = other.swing == PLANTED || other.swing > 0.75F;
                boolean due = moving && foot.ready && local >= grip;
                if (!due && (moving ? off <= cycle * 0.62F + 3.0F : !free || stillTicks <= 2 || off <= 2.4F && Math.abs(wrap(foot.yaw - yaw)) <= 24.0F)) {
                    continue;
                }
                foot.ready = false;
                foot.roll = due ? stride.roll * going : 10.0F;
                foot.height = Ease.lerp(running, stride.walkLift, stride.runLift) * (moving ? 1.0F : 0.7F) * (i == 1 ? 1.0F - 0.75F * stride.drag : 1.0F);
                // it left somewhere between the last tick and this one, at a run that matters
                foot.swing = due ? Math.max(0.001F, (local - grip) / (1.0F - grip)) : step;
                foot.swingO = foot.swing - step;
                target(foot, moving, hx, hz, length, unit, probe);
                foot.txO = foot.tx;
                foot.tyO = foot.ty;
                foot.tzO = foot.tz;
            } else {
                foot.swing += step;
                target(foot, moving, hx, hz, length, unit, probe);
            }
        }
    }

    /** Where a foot in the air will come down. */
    private void target(Foot foot, boolean moving, double hx, double hz, double length, float unit, Ground probe) {
        foot.tx = hx;
        foot.tz = hz;
        if (moving) {
            // the ground the body still covers before that, and half of what it covers after
            double lead = ((1.0F - foot.swing) * (1.0F - grip) + grip * 0.5F) * cycle * unit;
            foot.tx += vx / length * lead;
            foot.tz += vz / length * lead;
        }
        foot.ty = probe.height(foot.tx, y, foot.tz);
        foot.tyaw = yaw + Ease.clamp(turnRate * 3.0F, -20.0F, 20.0F);
    }

    private void swing(float turn, double dy) {
        float push = (ahead - aheadO) * 46.0F;
        float across = (side - sideO) * 46.0F;
        float beat = (phase - 0.3F) * (float) (2.0 * Math.PI);
        for (int i = 0; i < 3; i++) {
            springs[AHEAD][i].push(push);
            springs[AHEAD][i].tick(ahead * 26.0F);
            springs[SIDE][i].push(across);
            springs[SIDE][i].tick(side * 20.0F + (float) Math.cos(beat) * 3.0F * going);
            springs[UP][i].push((float) Ease.clamp((float) dy, -0.6F, 0.6F) * -3.0F);
            springs[UP][i].tick((float) Math.cos(beat * 2.0F) * 2.2F * going);
            springs[TWIST][i].carry(-Ease.clamp(turn, -20.0F, 20.0F) * 0.6F);
            springs[TWIST][i].tick(0.0F);
        }
        flinch.tick(0.0F);
        thud.tick(0.0F);
    }

    // ---- what a frame wants to know

    /** Where in the cycle of two steps the body is, 0 when the left foot touches down. */
    public float phase(float partial) {
        return fract(phase - advance * (1.0F - partial) + 1.0F);
    }

    /** Where a foot is in its own cycle, 0 when it touches down. */
    float local(Stride stride, int foot, float partial) {
        return fract(phase(partial) + 1.0F - stride.beat(foot, running(partial)));
    }

    /** Ground covered by two steps at this speed, in model units. */
    float cycle(float partial) {
        return Ease.lerp(partial, cycleO, cycle);
    }

    /** Share of the cycle a foot is on the ground. */
    float grip(float partial) {
        return Ease.lerp(partial, gripO, grip);
    }

    public float going(float partial) {
        return Ease.lerp(partial, goingO, going);
    }

    public float running(float partial) {
        return Ease.lerp(partial, runningO, running);
    }

    public float speed(float partial) {
        return Ease.lerp(partial, speedO, speed);
    }

    public float ahead(float partial) {
        return Ease.lerp(partial, aheadO, ahead);
    }

    public float side(float partial) {
        return Ease.lerp(partial, sideO, side);
    }

    public float air(float partial) {
        return Ease.lerp(partial, airO, air);
    }

    public float turning(float partial) {
        return Ease.lerp(partial, turnRateO, turnRate);
    }

    /** Speed upwards in blocks per tick. */
    public float rising() {
        return fall;
    }

    /** How far the drawn body is behind the real one after a step up or down, in model units. */
    float sink(float partial) {
        return Ease.lerp(partial, sinkO, sink);
    }

    float spring(int kind, int rate, float partial) {
        return springs[kind][rate].at(partial);
    }

    static float fract(float value) {
        return value - (float) Math.floor(value);
    }

    static float wrap(float degrees) {
        float angle = degrees % 360.0F;
        if (angle >= 180.0F) {
            angle -= 360.0F;
        }
        return angle < -180.0F ? angle + 360.0F : angle;
    }
}
