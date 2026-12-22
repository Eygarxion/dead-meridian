package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.SnareModel;
import com.eygarxion.deadmeridian.entity.Snare;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import org.joml.Vector4f;


public class SnareRenderer extends ZombieTypeRenderer<Snare, SnareModel> {
    private static final float SCALE = 0.86F;
    private static final int SEGMENTS = 16;
    private static final ResourceLocation TEXTURE = DeadMeridian.id("textures/entity/snare.png");
    private static final float U = 29.5F / 128.0F;
    private static final float V = 21.5F / 64.0F;

    public SnareRenderer(EntityRendererProvider.Context context) {
        super(context, new SnareModel(context.bakeLayer(SnareModel.LAYER)), 0.5F, "snare", SCALE);
    }

    @Override
    public boolean shouldRender(Snare entity, Frustum frustum, double x, double y, double z) {
        return super.shouldRender(entity, frustum, x, y, z) || entity.tongueOut(1.0F) > 0.0F;
    }

    @Override
    public void render(Snare entity, float yaw, float partialTick, PoseStack poseStack, MultiBufferSource buffers, int light) {
        super.render(entity, yaw, partialTick, poseStack, buffers, light);
        float reach = entity.tongueOut(partialTick);
        Vec3 target = entity.tongueEnd(partialTick);
        if (reach <= 0.0F || target == null) {
            return;
        }
        Vec3 origin = entity.getPosition(partialTick);
        Vec3 mouth = mouth(entity, partialTick);
        Vec3 end = mouth.add(target.subtract(origin).subtract(mouth).scale(reach));
        Vec3 span = end.subtract(mouth);
        double length = span.length();
        if (length < 0.05) {
            return;
        }
        Vector3f dir = new Vector3f((float) (span.x / length), (float) (span.y / length), (float) (span.z / length));
        Vector3f side = new Vector3f(dir).cross(Math.abs(dir.y) > 0.95F ? new Vector3f(1.0F, 0.0F, 0.0F) : new Vector3f(0.0F, 1.0F, 0.0F)).normalize();
        Vector3f up = new Vector3f(side).cross(dir).normalize();
        boolean taut = entity.tethered() != null;
        float wobble = (entity.tickCount + partialTick) * 0.7F;
        PoseStack.Pose pose = poseStack.last();
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityCutoutNoCull(TEXTURE));
        Vector3f[] centers = new Vector3f[SEGMENTS + 1];
        float[] radii = new float[SEGMENTS + 1];
        for (int i = 0; i <= SEGMENTS; i++) {
            float t = (float) i / SEGMENTS;
            float sag = Mth.sin(t * Mth.PI) * (taut ? 0.08F : 0.02F) * (float) Math.min(1.0, length / 6.0);
            float wave = Mth.sin(wobble + t * 11.0F) * 0.03F * Mth.sin(t * Mth.PI);
            centers[i] = new Vector3f((float) (mouth.x + span.x * t), (float) (mouth.y + span.y * t) - sag, (float) (mouth.z + span.z * t))
                    .add(new Vector3f(side).mul(wave));
            radii[i] = t > 0.92F ? 0.075F : Mth.lerp(t, 0.05F, 0.035F);
        }
        for (int i = 0; i < SEGMENTS; i++) {
            float shade = i % 2 == 0 ? 1.0F : 0.86F;
            for (int f = 0; f < 4; f++) {
                float a0 = f * Mth.HALF_PI;
                float a1 = a0 + Mth.HALF_PI;
                Vector3f n = offset(side, up, a0 + Mth.PI / 4.0F, 1.0F);
                quad(consumer, pose, centers[i], centers[i + 1], radii[i], radii[i + 1], side, up, a0, a1, n, shade, light);
            }
        }
    }

    private Vec3 mouth(Snare entity, float partialTick) {
        PoseStack stack = new PoseStack();
        float bodyYaw = Mth.rotLerp(partialTick, entity.yBodyRotO, entity.yBodyRot);
        stack.mulPose(Axis.YP.rotationDegrees(180.0F - bodyYaw));
        stack.scale(-1.0F, -1.0F, 1.0F);
        stack.scale(SCALE, SCALE, SCALE);
        stack.translate(0.0F, -1.501F, 0.0F);
        getModel().tongueTip(stack);
        Vector4f point = stack.last().pose().transform(new Vector4f(0.0F, 0.0F, 0.0F, 1.0F));
        return new Vec3(point.x(), point.y(), point.z());
    }

    private static Vector3f offset(Vector3f side, Vector3f up, float angle, float radius) {
        return new Vector3f(side).mul(Mth.cos(angle) * radius).add(new Vector3f(up).mul(Mth.sin(angle) * radius));
    }

    private static void quad(VertexConsumer consumer, PoseStack.Pose pose, Vector3f from, Vector3f to, float r0, float r1, Vector3f side, Vector3f up,
                             float a0, float a1, Vector3f normal, float shade, int light) {
        Vector3f p0 = new Vector3f(from).add(offset(side, up, a0, r0));
        Vector3f p1 = new Vector3f(from).add(offset(side, up, a1, r0));
        Vector3f p2 = new Vector3f(to).add(offset(side, up, a1, r1));
        Vector3f p3 = new Vector3f(to).add(offset(side, up, a0, r1));
        int color = (0xFF << 24) | ((int) (255 * shade) << 16) | ((int) (255 * shade) << 8) | (int) (255 * shade);
        for (Vector3f p : new Vector3f[]{p0, p1, p2, p3}) {
            consumer.addVertex(pose, p.x, p.y, p.z).setColor(color).setUv(U, V).setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(light).setNormal(pose, normal.x, normal.y, normal.z);
        }
    }
}
