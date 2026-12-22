package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.entity.projectile.SmokeGrenade;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;


public class SmokeGrenadeRenderer extends ThrowableRenderer<SmokeGrenade> {
    private static final ResourceLocation PUFF = DeadMeridian.id("textures/entity/smoke_puff.png");
    private static final int PUFFS = 190;

    public SmokeGrenadeRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public void render(SmokeGrenade entity, float yaw, float partialTick, PoseStack poseStack, MultiBufferSource buffers, int light) {
        super.render(entity, yaw, partialTick, poseStack, buffers, light);
        float age = entity.smokeAge(partialTick);
        if (age < 0.0F) {
            return;
        }
        float radius = entity.cloudRadius(partialTick);
        float density = entity.cloudDensity(partialTick);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityTranslucent(PUFF));
        RandomSource random = RandomSource.create(entity.getId() * 7919L);
        for (int i = 0; i < PUFFS; i++) {
            double angle = random.nextDouble() * Math.PI * 2.0;
            double reach = Math.sqrt(random.nextDouble());
            double height = random.nextDouble();
            float phase = random.nextFloat() * 100.0F;
            float size = (1.6F + random.nextFloat() * 1.3F) * Mth.clamp(radius / SmokeGrenade.MAX_RADIUS + 0.35F, 0.0F, 1.0F);
            float shade = 0.72F + random.nextFloat() * 0.2F;
            float spin = random.nextFloat() * 360.0F + age * (random.nextBoolean() ? 0.4F : -0.4F);
            float drift = Mth.sin((age + phase) * 0.02F) * 0.25F;
            float x = (float) (Math.cos(angle) * reach * radius) + drift;
            float z = (float) (Math.sin(angle) * reach * radius) - drift;
            float y = (float) (0.3 + height * radius * 0.8 * (1.0 - reach * 0.4)) + Mth.sin((age + phase) * 0.03F) * 0.15F;
            poseStack.pushPose();
            poseStack.translate(x, y, z);
            poseStack.mulPose(entityRenderDispatcher.cameraOrientation());
            poseStack.mulPose(Axis.ZP.rotationDegrees(spin));
            PoseStack.Pose pose = poseStack.last();
            int alpha = (int) (density * 215.0F);
            int c = (int) (shade * 255.0F);
            vertex(consumer, pose, -size, -size, 0.0F, 1.0F, c, alpha, light);
            vertex(consumer, pose, size, -size, 1.0F, 1.0F, c, alpha, light);
            vertex(consumer, pose, size, size, 1.0F, 0.0F, c, alpha, light);
            vertex(consumer, pose, -size, size, 0.0F, 0.0F, c, alpha, light);
            poseStack.popPose();
        }
    }

    private static void vertex(VertexConsumer consumer, PoseStack.Pose pose, float x, float y, float u, float v, int shade, int alpha, int light) {
        consumer.addVertex(pose, x, y, 0.0F).setColor(shade, shade, shade, alpha).setUv(u, v)
                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose, 0.0F, 1.0F, 0.0F);
    }
}
