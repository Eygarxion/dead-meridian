package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.client.render.Bend;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.IdentityHashMap;
import java.util.Map;

public final class Puppet {
    private static final float NECK = 24.016F;
    private static final float WAIST = 8.0F;
    private static final float ELBOW = 4.0F;
    private static final float KNEE = 6.0F;
    private static final float WRIST = 9.0F;
    private static final float SMALL = 2.0F / 3.0F;

    private static final Bend[] BENDS = {new Bend(), new Bend(), new Bend(), new Bend(), new Bend()};
    private static final Matrix4f NEAR = new Matrix4f();
    private static final Matrix4f FAR = new Matrix4f();
    private static final Matrix3f TURN = new Matrix3f();
    private static final Quaternionf GOAL = new Quaternionf();
    private static final Quaternionf NOW = new Quaternionf();
    private static final Quaternionf BY = new Quaternionf();
    private static final Vector3f SPOT = new Vector3f();
    private static final Vector3f ANGLES = new Vector3f();
    private static final Map<HumanoidModel<?>, PartPose[]> KEPT = new IdentityHashMap<>();

    private Puppet() {
    }

    public static void pose(HumanoidModel<?> model, Actor actor, Matrix4f shift, float weight) {
        KEPT.computeIfAbsent(model, Puppet::keep);
        Pose pose = actor.pose;
        world(pose, shift, actor.head, NEAR);
        place(model.head, model.young ? SMALL : 1.0F, weight);
        world(pose, shift, actor.chest, NEAR);
        SPOT.set(0.0F, 8.0F, 0.0F);
        NEAR.translate(SPOT);
        world(pose, shift, actor.hips, FAR);
        place(model.body, 1.0F, weight);
        if (!stiff(model.body)) {
            bend(model.body, BENDS[0], 0.0F, WAIST, 0.0F, weight);
        }
        for (int side = 0; side < 2; side++) {
            float out = side == 0 ? 1.0F : -1.0F;
            ModelPart arm = side == 0 ? model.leftArm : model.rightArm;
            Limb limb = actor.arms[side];
            world(pose, shift, limb.upper, NEAR);
            if (stiff(arm)) {
                straighten(pose, shift, limb, 0.0F);
                place(arm, 1.0F, weight);
            } else {
                world(pose, shift, limb.lower, FAR);
                place(arm, 1.0F, weight);
                bend(arm, BENDS[1 + side], out, ELBOW, 0.0F, weight);
                world(pose, shift, limb.lower, NEAR);
                world(pose, shift, limb.end, FAR);
                between(weight);
                BENDS[1 + side].hand(out, WRIST, 0.0F, BY);
            }
            ModelPart leg = side == 0 ? model.leftLeg : model.rightLeg;
            limb = actor.legs[side];
            world(pose, shift, limb.upper, NEAR);
            if (stiff(leg)) {
                straighten(pose, shift, limb, 12.0F);
                place(leg, 1.0F, weight);
            } else {
                world(pose, shift, limb.lower, FAR);
                place(leg, 1.0F, weight);
                bend(leg, BENDS[3 + side], 0.0F, KNEE, 0.0F, weight);
            }
        }
        model.hat.copyFrom(model.head);
        if (model instanceof PlayerModel<?> player) {
            player.leftSleeve.copyFrom(model.leftArm);
            player.rightSleeve.copyFrom(model.rightArm);
            player.leftPants.copyFrom(model.leftLeg);
            player.rightPants.copyFrom(model.rightLeg);
            player.jacket.copyFrom(model.body);
        }
    }

    public static void rest(EntityModel<?> model) {
        PartPose[] kept = KEPT.isEmpty() ? null : KEPT.remove(model);
        if (kept == null) {
            return;
        }
        ModelPart[] parts = parts((HumanoidModel<?>) model);
        for (int i = 0; i < parts.length; i++) {
            parts[i].loadPose(kept[i]);
            Bend.put(parts[i], null);
        }
    }

    private static PartPose[] keep(HumanoidModel<?> model) {
        ModelPart[] parts = parts(model);
        PartPose[] poses = new PartPose[parts.length];
        for (int i = 0; i < parts.length; i++) {
            poses[i] = parts[i].storePose();
        }
        return poses;
    }

    private static ModelPart[] parts(HumanoidModel<?> model) {
        if (model instanceof PlayerModel<?> player) {
            return new ModelPart[]{model.head, model.hat, model.body, model.leftArm, model.rightArm, model.leftLeg, model.rightLeg,
                    player.leftSleeve, player.rightSleeve, player.leftPants, player.rightPants, player.jacket};
        }
        return new ModelPart[]{model.head, model.hat, model.body, model.leftArm, model.rightArm, model.leftLeg, model.rightLeg};
    }

    private static boolean stiff(ModelPart part) {
        return ((Object) part).getClass() != ModelPart.class;
    }

    private static void straighten(Pose pose, Matrix4f shift, Limb limb, float length) {
        world(pose, shift, limb.end, FAR);
        Vector3f way = FAR.getTranslation(new Vector3f()).sub(NEAR.m30(), NEAR.m31(), NEAR.m32());
        if (length > 0.0F) {
            float drop = Ease.clamp(way.y / length, -1.0F, 1.0F);
            float flat = (float) Math.sqrt(way.x * way.x + way.z * way.z);
            float wide = (float) Math.sqrt(1.0F - drop * drop);
            way.set(flat < 0.01F ? 0.0F : way.x / flat * wide, drop, flat < 0.01F ? wide : way.z / flat * wide);
        }
        if (way.lengthSquared() < 1.0E-4F) {
            return;
        }
        Vector3f now = NEAR.transformDirection(new Vector3f(0.0F, -1.0F, 0.0F));
        Quaternionf turn = new Quaternionf().rotationTo(now, way.normalize()).mul(NEAR.getNormalizedRotation(new Quaternionf()));
        NEAR.translationRotate(NEAR.m30(), NEAR.m31(), NEAR.m32(), turn);
    }

    private static void world(Pose pose, Matrix4f shift, int bone, Matrix4f into) {
        shift.mul(pose.world(bone), into);
    }

    private static void place(ModelPart part, float size, float weight) {
        NEAR.getTranslation(SPOT);
        part.x += (-SPOT.x * size - part.x) * weight;
        part.y += ((NECK - SPOT.y) * size - part.y) * weight;
        part.z += (SPOT.z * size - part.z) * weight;
        flip(NEAR, GOAL);
        NOW.rotationZYX(part.zRot, part.yRot, part.xRot).slerp(GOAL, weight);
        TURN.set(NOW).getEulerAnglesZYX(ANGLES);
        part.setRotation(ANGLES.x, ANGLES.y, ANGLES.z);
    }

    private static void bend(ModelPart part, Bend bend, float x, float y, float z, float weight) {
        between(weight);
        bend.set(x, y, z, BY);
        Bend.put(part, bend);
    }

    private static void between(float weight) {
        flip(NEAR, GOAL);
        flip(FAR, NOW);
        BY.identity().slerp(GOAL.conjugate().mul(NOW), weight);
    }

    private static void flip(Matrix4f from, Quaternionf into) {
        from.getNormalizedRotation(into);
        into.x = -into.x;
        into.y = -into.y;
    }
}
