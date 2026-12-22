package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.model.BulwarkModel;
import com.eygarxion.deadmeridian.entity.Bulwark;
import net.minecraft.client.renderer.entity.EntityRendererProvider;


public class BulwarkRenderer extends ZombieTypeRenderer<Bulwark, BulwarkModel> {
    public BulwarkRenderer(EntityRendererProvider.Context context) {
        super(context, new BulwarkModel(context.bakeLayer(BulwarkModel.LAYER)), 1.2F, "bulwark", 1.3F);
    }
}
