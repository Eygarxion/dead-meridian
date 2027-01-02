package com.eygarxion.deadmeridian.client.rig;

import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

final class Stiff {
    private static final float TALL = 24.0F;
    private static final float NECK = 24.016F;
    private static final float LEG = 12.0F;
    private static final float ARM = 10.0F;

    private static final class Bar {
        private final int from;
        private final int to;
        private final Vector3f start;
        private final Vector3f end;
        private final Vector3f at = new Vector3f();
        private final Vector3f tip = new Vector3f();
        private final Quaternionf turn = new Quaternionf();

        private Bar(Skeleton bones, String from, String to, float x, float y, float length) {
            this.from = bones.find(from);
            this.to = bones.find(to);
            start = local(bones, this.from, x, y);
            end = local(bones, this.to, x, y - length);
        }

        private static Vector3f local(Skeleton bones, int bone, float x, float y) {
            return new Vector3f(x - bones.joint(bone, 0), y - bones.joint(bone, 1), -bones.joint(bone, 2));
        }

        private void read(Pose pose, Vector3f way, Quaternionf swing) {
            pose.world(from).transformPosition(start, at);
            pose.world(from).getNormalizedRotation(turn);
            pose.world(to).transformPosition(end, tip);
            tip.sub(at, way);
            if (way.lengthSquared() > 1.0E-4F) {
                Vector3f down = turn.transform(new Vector3f(0.0F, -1.0F, 0.0F));
                turn.premul(swing.rotationTo(down, way.normalize()));
            }
        }
    }

    private final Rig rig;
    private final int head;
    private final Vector3f skull;
    private final Bar body;
    private final Bar[] arms;
    private final Bar[] legs;
    private final Vector3f way = new Vector3f();
    private final Vector3f spot = new Vector3f();
    private final Quaternionf swing = new Quaternionf();
    private final Matrix3f turn = new Matrix3f();

    Stiff(Rig rig) {
        this.rig = rig;
        Skeleton bones = rig.bones;
        head = bones.find("head");
        skull = Bar.local(bones, head, 0.0F, TALL);
        body = new Bar(bones, "chest", "waist", 0.0F, TALL, LEG);
        arms = new Bar[]{new Bar(bones, "arm_l", "hand_l", -5.0F, TALL - 2.0F, ARM), new Bar(bones, "arm_r", "hand_r", 5.0F, TALL - 2.0F, ARM)};
        legs = new Bar[]{new Bar(bones, "leg_l", "foot_l", -1.9F, LEG, LEG), new Bar(bones, "leg_r", "foot_r", 1.9F, LEG, LEG)};
    }

    void pose(HumanoidModel<?> model) {
        Pose pose = rig.pose;
        float sole = Float.MAX_VALUE;
        float low = Float.MAX_VALUE;
        for (Bar leg : legs) {
            leg.read(pose, way, swing);
            sole = Math.min(sole, leg.tip.y);
            low = Math.min(low, leg.at.y + way.y * LEG);
        }
        float rise = sole - low;
        body.read(pose, way, swing);
        place(model.body, body.at, body.turn, rise);
        for (int side = 0; side < 2; side++) {
            arms[side].read(pose, way, swing);
            place(side == 0 ? model.leftArm : model.rightArm, arms[side].at, arms[side].turn, rise);
            place(side == 0 ? model.leftLeg : model.rightLeg, legs[side].at, legs[side].turn, rise);
        }
        pose.world(head).transformPosition(skull, spot);
        place(model.head, spot, pose.world(head).getNormalizedRotation(swing), rise);
        model.hat.copyFrom(model.head);
    }

    private void place(ModelPart part, Vector3f at, Quaternionf facing, float rise) {
        part.setPos(-at.x, NECK - at.y - rise, at.z);
        facing.x = -facing.x;
        facing.y = -facing.y;
        turn.set(facing).getEulerAnglesZYX(way);
        part.setRotation(way.x, way.y, way.z);
    }

    static void rest(HumanoidModel<?> model) {
        for (ModelPart part : new ModelPart[]{model.head, model.hat, model.body, model.leftArm, model.rightArm, model.leftLeg, model.rightLeg}) {
            PartPose usual = part.getInitialPose();
            part.setPos(usual.x, usual.y, usual.z);
            part.setRotation(usual.xRot, usual.yRot, usual.zRot);
        }
    }
}
