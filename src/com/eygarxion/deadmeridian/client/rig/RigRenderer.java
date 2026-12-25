package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.entity.DeadMeridianZombie;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

public class RigRenderer<T extends DeadMeridianZombie> extends MobRenderer<T, RigModel<T>> {
    private final ResourceLocation texture;

    public RigRenderer(EntityRendererProvider.Context context, String name, float shadow, RigModel.Reader<T> reader) {
        super(context, new RigModel<>(RigLoader.load(context.getResourceManager(), name), reader), shadow);
        texture = RigLoader.texture(name);
        addLayer(new Glow(RenderType.eyes(RigLoader.texture(name + "_glow"))));
    }

    @Override
    public ResourceLocation getTextureLocation(T mob) {
        return texture;
    }

    @Override
    protected void scale(T mob, PoseStack stack, float partial) {
        float scale = model.rig.scale;
        stack.scale(scale, scale, scale);
    }

    /** A dying mob falls by itself, the game does not have to tip it over. */
    @Override
    protected float getFlipDegrees(T mob) {
        return 0.0F;
    }

    /** Arms and heads reach out of the box the mob is hit in. */
    @Override
    public boolean shouldRender(T mob, Frustum frustum, double x, double y, double z) {
        return super.shouldRender(mob, frustum, x, y, z)
                || mob.shouldRender(x, y, z) && frustum.isVisible(mob.getBoundingBoxForCulling().inflate(mob.getBbHeight() * 0.5));
    }

    private final class Glow extends RenderLayer<T, RigModel<T>> {
        private final RenderType type;

        private Glow(RenderType type) {
            super(RigRenderer.this);
            this.type = type;
        }

        @Override
        public void render(PoseStack stack, MultiBufferSource buffers, int light, T mob, float limbSwing, float limbSwingAmount,
                           float partial, float ageInTicks, float netHeadYaw, float headPitch) {
            if (mob.isInvisible()) {
                return;
            }
            VertexConsumer out = buffers.getBuffer(type);
            // the light is added to what is there, so the brightest parts are simply drawn twice
            for (float left = model.glow(); left > 0.01F; left -= 1.0F) {
                int shade = Mth.clamp((int) (left * 255.0F), 0, 255);
                model.draw(stack, out, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, 0xFF000000 | shade << 16 | shade << 8 | shade, true);
            }
        }
    }
}
