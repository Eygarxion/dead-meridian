package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.BanditModel;
import com.eygarxion.deadmeridian.entity.Bandit;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.resources.ResourceLocation;


public class BanditRenderer extends HumanoidMobRenderer<Bandit, BanditModel> {
    private static final ResourceLocation[] SKINS = new ResourceLocation[Bandit.OUTFITS];

    static {
        for (int i = 0; i < SKINS.length; i++) {
            SKINS[i] = DeadMeridian.id("textures/entity/bandit/bandit_" + i + ".png");
        }
    }

    public BanditRenderer(EntityRendererProvider.Context context) {
        super(context, new BanditModel(context.bakeLayer(BanditModel.LAYER)), 0.5F);
        addLayer(new BanditArmorLayer(this, new HumanoidModel<>(context.bakeLayer(ModelLayers.PLAYER_INNER_ARMOR)),
                new HumanoidModel<>(context.bakeLayer(ModelLayers.PLAYER_OUTER_ARMOR)), context.getModelManager()));
    }

    @Override
    public ResourceLocation getTextureLocation(Bandit bandit) {
        return SKINS[Math.floorMod(bandit.outfit(), SKINS.length)];
    }

    @Override
    protected void scale(Bandit bandit, PoseStack poseStack, float partialTick) {
        poseStack.scale(0.9375F, 0.9375F, 0.9375F);
    }
}
