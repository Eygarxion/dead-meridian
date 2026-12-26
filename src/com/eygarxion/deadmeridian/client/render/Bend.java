package com.eygarxion.deadmeridian.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.geom.ModelPart;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

public final class Bend {
    public interface Painter {
        void paint(PoseStack stack, VertexConsumer out);
    }

    private static final float PIXEL = 1.0F / 16.0F;
    private static final ClipConsumer CUT = new ClipConsumer();

    private final Vector3f joint = new Vector3f();
    private final Matrix4f turn = new Matrix4f();
    private final Matrix4f hand = new Matrix4f();

    public void set(float x, float y, float z, Quaternionf by) {
        joint.set(x, y, z).mul(PIXEL);
        turn.translation(joint).rotate(by).translate(-joint.x, -joint.y, -joint.z);
        hand.identity();
    }

    public void hand(float x, float y, float z, Quaternionf by) {
        hand.translation(x * PIXEL, y * PIXEL, z * PIXEL).rotate(by).translate(-x * PIXEL, -y * PIXEL, -z * PIXEL);
    }

    public static Bend of(ModelPart part) {
        return ((Bendable) (Object) part).deadmeridian$bend();
    }

    public static void put(ModelPart part, Bend bend) {
        ((Bendable) (Object) part).deadmeridian$bend(bend);
    }

    public static void follow(ModelPart part, PoseStack stack, float down) {
        Bend bend = of(part);
        if (bend != null && down * PIXEL > bend.joint.y) {
            stack.mulPose(bend.turn);
        }
    }

    public static void hold(ModelPart arm, PoseStack stack) {
        Bend bend = of(arm);
        if (bend != null) {
            stack.mulPose(bend.turn);
            stack.mulPose(bend.hand);
        }
    }

    public void draw(ModelPart part, PoseStack stack, VertexConsumer out, Painter painter) {
        stack.pushPose();
        part.translateAndRotate(stack);
        Matrix4f near = new Matrix4f(stack.last().pose());
        stack.popPose();
        Matrix4f far = near.mul(turn, new Matrix4f());
        Vector3f way = new Vector3f(near.m10(), near.m11(), near.m12()).normalize().add(new Vector3f(far.m10(), far.m11(), far.m12()).normalize());
        if (way.lengthSquared() < 1.0E-4F) {
            way.set(near.m10(), near.m11(), near.m12());
        }
        way.normalize();
        float at = way.dot(near.transformPosition(joint, new Vector3f()));
        painter.paint(stack, CUT.begin(out, -way.x, -way.y, -way.z, at));
        stack.pushPose();
        PoseStack.Pose pose = stack.last();
        Matrix4f swing = far.mul(near.invert());
        pose.normal().set(new Matrix3f(swing).mul(pose.normal()));
        pose.pose().set(swing.mul(pose.pose()));
        painter.paint(stack, CUT.begin(out, way.x, way.y, way.z, -at));
        stack.popPose();
    }
}
