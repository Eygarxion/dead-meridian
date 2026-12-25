package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.rig.RigRenderer;
import com.eygarxion.deadmeridian.entity.Swollen;
import net.minecraft.client.renderer.entity.EntityRendererProvider;

public class SwollenRenderer extends RigRenderer<Swollen> {
    public SwollenRenderer(EntityRendererProvider.Context context) {
        super(context, "swollen", 0.75F, (mob, cue) -> {
        });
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
