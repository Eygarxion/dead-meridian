package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.model.SwollenModel;
import com.eygarxion.deadmeridian.entity.Swollen;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;


public class SwollenRenderer extends ZombieTypeRenderer<Swollen, SwollenModel> {
    public SwollenRenderer(EntityRendererProvider.Context context) {
        super(context, new SwollenModel(context.bakeLayer(SwollenModel.LAYER)), 0.75F, "swollen", 0.92F);
    }

    @Override
    protected void scale(Swollen entity, PoseStack poseStack, float partialTick) {
        super.scale(entity, poseStack, partialTick);
        if (entity.deathTime > 0) {
            float swell = Math.min(1.0F, (entity.deathTime + partialTick) / Swollen.BURST_DELAY);
            float pulse = 1.0F + swell * 0.38F + (float) Math.sin((entity.deathTime + partialTick) * 2.6F) * 0.03F * swell;
            poseStack.scale(pulse, 1.0F + swell * 0.18F, pulse);
        }
    }

    @Override
    protected float getFlipDegrees(Swollen entity) {
        return 0.0F;
    }

    @Override
    protected boolean isShaking(Swollen entity) {
        return entity.deathTime > 0 || super.isShaking(entity);
    }

    @Override
    protected float getWhiteOverlayProgress(Swollen entity, float partialTick) {
        if (entity.deathTime <= 0) {
            return 0.0F;
        }
        float t = (entity.deathTime + partialTick) / Swollen.BURST_DELAY;
        return (int) (t * 8.0F) % 2 == 0 ? 0.0F : 0.6F * t;
    }
}
