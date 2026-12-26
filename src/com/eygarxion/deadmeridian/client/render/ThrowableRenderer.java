package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.entity.projectile.BouncingThrowable;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.ItemDisplayContext;

public class ThrowableRenderer<T extends ThrowableItemProjectile> extends EntityRenderer<T> {
    private final ItemRenderer itemRenderer;

    public ThrowableRenderer(EntityRendererProvider.Context context) {
        super(context);
        itemRenderer = context.getItemRenderer();
        shadowRadius = 0.12F;
    }

    @Override
    public void render(T entity, float yaw, float partialTick, PoseStack poseStack, MultiBufferSource buffers, int light) {
        if (entity.tickCount < 2 && entityRenderDispatcher.camera.getEntity().distanceToSqr(entity) < 12.25) {
            return;
        }
        poseStack.pushPose();
        boolean resting = entity instanceof BouncingThrowable bouncing && bouncing.isResting();
        poseStack.translate(0.0F, resting ? 0.06F : 0.12F, 0.0F);
        poseStack.mulPose(Axis.YP.rotationDegrees(resting ? (entity.getId() * 47) % 360 : -Mth.lerp(partialTick, entity.yRotO, entity.getYRot())));
        if (resting) {
            poseStack.mulPose(Axis.ZP.rotationDegrees(90.0F));
        } else {
            poseStack.mulPose(Axis.XP.rotationDegrees((entity.tickCount + partialTick) * 28.0F));
        }
        itemRenderer.renderStatic(entity.getItem(), ItemDisplayContext.GROUND, light, OverlayTexture.NO_OVERLAY, poseStack, buffers, entity.level(),
                entity.getId());
        poseStack.popPose();
        super.render(entity, yaw, partialTick, poseStack, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(T entity) {
        return TextureAtlas.LOCATION_BLOCKS;
    }
}
