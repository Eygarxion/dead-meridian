package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.client.rig.Performance;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.List;

public final class FinisherCamera {
    private static final float IN = 7.0F;
    private static final float OUT = 9.0F;
    private static final double FRAME = 3.5;
    private static final double SKIN = 0.16;
    private static final double FACE = 0.66;
    private static final double TIGHT = 1.5;
    private static final double CRAMPED = 1.3;
    private static final float[][] VIEWS = {{66.0F, -13.0F, 1.0F}, {40.0F, -14.0F, 0.84F}, {62.0F, -40.0F, 0.72F}, {22.0F, -22.0F, 0.76F},
            {22.0F, -12.0F, 0.7F}, {30.0F, -44.0F, 0.66F}, {7.0F, -42.0F, 0.72F}, {7.0F, -24.0F, 0.68F}, {7.0F, -11.0F, 0.62F}};

    private static FinisherStage.Show show;
    private static boolean eyes;
    private static float side;
    private static float tilt;
    private static float near;
    private static float cut;
    private static float drawn;
    private static float yaw;
    private static float pitch;
    private static double far;
    private static double away;
    private static Vec3 eye;
    private static Vec3 focus;
    private static float shake;
    private static float shakeO;
    private static int age;

    private FinisherCamera() {
    }

    static void start(FinisherStage.Show started, boolean firstPerson) {
        show = started;
        eyes = firstPerson;
        drawn = Float.NaN;
        shake = shakeO = 0.0F;
        age = 0;
        if (!eyes && !roomy(Minecraft.getInstance())) {
            eyes = true;
        }
        if (show != null) {
            show.performance.inside = eyes;
        }
    }

    private static boolean roomy(Minecraft mc) {
        if (mc.player == null || mc.level == null || show == null) {
            return false;
        }
        away = Mth.clamp(FRAME / (2.0 * Math.tan(mc.options.fov().get() * 0.5 * Mth.DEG_TO_RAD)), 2.1, 3.4);
        show.performance.frame(0.0F);
        Vec3 me = show.world(show.performance.performer.middle(new Vector3f()));
        Vec3 other = show.world(show.performance.victim.middle(new Vector3f()));
        focus = me.lerp(other, 0.5).add(0.0, 0.12, 0.0);
        near = Mth.wrapDegrees(mc.gameRenderer.getMainCamera().getYRot() - show.yaw) > 0.0F ? 1.0F : -1.0F;
        cut = 0.0F;
        return choose(mc.player, away, 4.0F, 60.0F, 0.0) >= TIGHT;
    }

    private static double choose(Player player, double wide, float from, float to, double least) {
        List<LivingEntity> crowd = player.level().getEntitiesOfClass(LivingEntity.class, new AABB(focus, focus).inflate(wide + 1.0),
                mob -> mob.getId() != show.performer && mob.getId() != show.victim && !mob.isInvisible());
        double[] best = {least, 0.0};
        if (show.clip.view != 0.0F) {
            weigh(player, crowd, wide, show.clip.view, -14.0F, 1.2, from, to, best);
        }
        for (float[] view : VIEWS) {
            weigh(player, crowd, wide, near * view[0], view[1], view[2], from, to, best);
            weigh(player, crowd, wide, -near * view[0], view[1], view[2] * 0.88, from, to, best);
        }
        return best[1];
    }

    private static void weigh(Player player, List<LivingEntity> crowd, double wide, float turn, float lift, double worth, float from, float to,
            double[] best) {
        double free = Math.min(open(player, focus, way(turn, lift, from), wide), open(player, focus, way(turn, lift, to), wide));
        worth *= free * clear(crowd, turn, lift, from, to, free);
        if (worth > best[0]) {
            best[0] = worth;
            best[1] = free;
            side = turn;
            tilt = lift;
        }
    }

    private static double clear(List<LivingEntity> crowd, float side, float tilt, float from, float to, double free) {
        double part = 1.0;
        for (LivingEntity mob : crowd) {
            Vec3 at = mob.getBoundingBox().getCenter().subtract(focus);
            for (int i = 0; i < 3; i++) {
                if (between(at, way(side, tilt, Mth.lerp(i * 0.5F, from, to)), free + 0.4, mob.getBbWidth() * 0.5 + 0.45)) {
                    part *= 0.6;
                    break;
                }
            }
        }
        return part;
    }

    private static boolean between(Vec3 at, Vec3 way, double far, double wide) {
        return at.distanceTo(way.scale(Mth.clamp(at.dot(way), 0.0, far))) < wide;
    }

    static boolean hides(LivingEntity mob) {
        if (show == null || eyes || eye == null || focus == null || mob.getId() == show.performer || mob.getId() == show.victim) {
            return false;
        }
        Vec3 at = mob.getBoundingBox().getCenter();
        if (at.distanceTo(eye) < 0.9 + mob.getBbWidth()) {
            return true;
        }
        Vec3 way = eye.subtract(focus);
        double length = way.length();
        return length > 0.5 && at.distanceTo(focus) > 0.9 && between(at.subtract(focus), way.scale(1.0 / length), length,
                mob.getBbWidth() * 0.5 + 0.35);
    }

    static boolean behind() {
        Vec3 front = show.world(show.performance.performer.facing(new Vector3f())).subtract(show.origin);
        return Math.abs(Mth.wrapDegrees(yaw(front) - yaw)) > 68.0F;
    }

    static float lowered(float partial) {
        if (show == null || !eyes) {
            return 1.0F;
        }
        float time = show.time(partial);
        return Mth.clamp(Math.min(time / 2.5F, (show.clip.length - time) / 4.0F), 0.0F, 1.0F);
    }

    static boolean eyes() {
        return eyes;
    }

    static void jolt(float strength) {
        shake = Math.max(shake, strength);
    }

    static void tick() {
        shakeO = shake;
        shake *= 0.74F;
        age++;
    }

    private static float shaken(float partial, float rate, float phase) {
        float amount = Mth.lerp(partial, shakeO, shake);
        return amount < 0.01F ? 0.0F : Mth.sin((age + partial) * rate + phase) * amount * (eyes ? 1.6F : 0.9F);
    }

    static float roll(float partial) {
        return shaken(partial, 2.1F, 0.7F) * 1.3F;
    }

    public static float[] view(Vec3 from, float fromYaw, float fromPitch, float partial) {
        Minecraft mc = Minecraft.getInstance();
        if (!FinisherClient.active() || show == null || mc.player == null || mc.level == null) {
            return null;
        }
        float time = show.time(partial);
        show.performance.frame(time);
        boolean first = Float.isNaN(drawn);
        float passed = first ? 0.0F : Mth.clamp(time - drawn, 0.0F, 4.0F);
        drawn = time;
        if (eyes) {
            look(mc.player, first, passed, time);
        } else {
            watch(mc.player, first, passed, time);
        }
        float blend = Mth.clamp(Math.min(time / IN, (show.clip.length - time) / OUT), 0.0F, 1.0F);
        blend = blend * blend * (3.0F - 2.0F * blend);
        Vec3 at = eyes ? from.lerp(eye, blend) : around(mc.player, mc.player.getEyePosition(partial), from, blend);
        float turn = Mth.rotLerp(blend, fromYaw, yaw);
        float lift = Mth.lerp(blend, fromPitch, pitch);
        if (!eyes && blend > 0.0F && blend < 1.0F) {
            Vec3 ahead = from.add(Vec3.directionFromRotation(fromPitch, fromYaw).scale(from.distanceTo(mc.player.getEyePosition(partial))));
            Vec3 aim = ahead.lerp(focus, blend).subtract(at);
            turn = yaw(aim);
            lift = pitch(aim);
        }
        return new float[]{(float) at.x, (float) at.y, (float) at.z, turn + shaken(partial, 3.1F, 0.0F), lift + shaken(partial, 3.9F, 1.9F)};
    }

    private static Vec3 around(Player player, Vec3 middle, Vec3 from, float blend) {
        Vec3 start = from.subtract(middle);
        Vec3 stop = eye.subtract(middle);
        if (blend <= 0.0F || blend >= 1.0F || start.horizontalDistance() < 0.1 || stop.horizontalDistance() < 0.1) {
            return from.lerp(eye, blend);
        }
        double length = Mth.lerp(blend, start.length(), stop.length());
        Vec3 way = Vec3.directionFromRotation(Mth.lerp(blend, pitch(start), pitch(stop)), Mth.rotLerp(blend, yaw(start), yaw(stop)));
        return middle.add(way.scale(Math.min(length, open(player, middle, way, length))));
    }

    private static void look(Player player, boolean first, float passed, float time) {
        Performance act = show.performance;
        Vector3f spot = new Vector3f();
        Vec3 goal = show.world(act.performer.head(0.0F, 3.9F, 4.2F, spot));
        Vec3 front = show.world(act.performer.head(0.0F, 3.9F, 12.0F, spot)).subtract(goal);
        Vec3 face = show.world(act.victim.head(0.0F, 4.0F, 0.0F, spot));
        Vec3 chest = show.world(act.victim.middle(spot));
        Vec3 apart = goal.subtract(face);
        double near = apart.length();
        if (near < FACE && near > 1.0E-3) {
            goal = face.add(apart.scale(FACE / near));
        }
        Vec3 own = player.getEyePosition(1.0F);
        HitResult wall = player.level().clip(new ClipContext(own, goal, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, player));
        if (wall.getType() != HitResult.Type.MISS) {
            goal = wall.getLocation().subtract(goal.subtract(own).normalize().scale(0.12));
        }
        eye = first || eye == null ? goal : eye.lerp(goal, 1.0F - Math.exp(-1.1F * passed));
        Vec3 aim = face.lerp(chest, 0.35).subtract(eye);
        float late = Mth.clamp((time - show.clip.kill + 3.0F) / 9.0F, 0.0F, 1.0F);
        float follow = Mth.lerp(late, 0.55F, 0.86F) * (float) Mth.clamp((aim.length() - 0.35) / 0.5, 0.25, 1.0);
        float goalYaw = Mth.rotLerp(follow, yaw(front), yaw(aim));
        float goalPitch = Mth.clamp(Mth.lerp(follow, pitch(front), pitch(aim)), -70.0F, 78.0F);
        float part = first ? 1.0F : 1.0F - (float) Math.exp(-0.42F * passed);
        yaw = Mth.rotLerp(part, first ? goalYaw : yaw, goalYaw);
        pitch = Mth.lerp(part, first ? goalPitch : pitch, goalPitch);
    }

    private static void watch(Player player, boolean first, float passed, float time) {
        Performance act = show.performance;
        Vector3f spot = new Vector3f();
        Vec3 me = show.world(act.performer.middle(spot));
        Vec3 other = show.world(act.victim.middle(spot));
        Vec3 goal = me.lerp(other, 0.5).add(0.0, 0.12, 0.0);
        focus = first || focus == null ? goal : focus.lerp(goal, 1.0F - Math.exp(-0.28F * passed));
        double wide = away + Math.max(0.0, me.distanceTo(other) - 1.2) * 0.75;
        Vec3 way = way(side, tilt, time);
        double free = open(player, focus, way, wide);
        if (free < CRAMPED && time - cut > 8.0F) {
            cut = time;
            if (choose(player, wide, time, Math.min(time + 24.0F, show.clip.length), free * 1.4) > 0.0) {
                way = way(side, tilt, time);
                free = open(player, focus, way, wide);
                far = free;
            }
        }
        far = first ? free : free < far ? Mth.lerp(1.0 - Math.exp(-1.6F * passed), far, free) : Mth.lerp(1.0 - Math.exp(-0.12F * passed), far, free);
        eye = focus.add(way.scale(Math.min(far, free)));
        Vec3 aim = focus.subtract(eye);
        yaw = yaw(aim);
        pitch = pitch(aim);
    }

    private static Vec3 way(float side, float tilt, float time) {
        return Vec3.directionFromRotation(tilt, show.yaw + side * (1.0F + time * 0.0064F) + 180.0F);
    }

    private static double open(Player player, Vec3 from, Vec3 way, double wide) {
        double least = wide;
        for (int i = 0; i < 8; i++) {
            Vec3 off = new Vec3((i & 1) * 2 - 1, (i >> 1 & 1) * 2 - 1, (i >> 2 & 1) * 2 - 1).scale(SKIN);
            Vec3 start = from.add(off.scale(0.6));
            HitResult hit = player.level().clip(new ClipContext(start, from.add(way.scale(wide)).add(off), ClipContext.Block.VISUAL,
                    ClipContext.Fluid.NONE, player));
            if (hit.getType() != HitResult.Type.MISS) {
                least = Math.min(least, hit.getLocation().distanceTo(start) - 0.08);
            }
        }
        return Math.max(0.35, least);
    }

    private static float yaw(Vec3 way) {
        return (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private static float pitch(Vec3 way) {
        return (float) -(Mth.atan2(way.y, way.horizontalDistance()) * Mth.RAD_TO_DEG);
    }
}
