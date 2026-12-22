package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.model.TurnedModel;
import com.eygarxion.deadmeridian.entity.Turned;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;


public class TurnedRenderer extends MobRenderer<Turned, TurnedModel> {
    private static final ResourceLocation DECAY = DeadMeridian.id("textures/entity/turned_decay.png");

    private final TurnedModel wide;
    private final TurnedModel slim;

    public TurnedRenderer(EntityRendererProvider.Context context) {
        super(context, new TurnedModel(context.bakeLayer(ModelLayers.PLAYER), false), 0.5F);
        this.wide = getModel();
        this.slim = new TurnedModel(context.bakeLayer(ModelLayers.PLAYER_SLIM), true);
        addLayer(new DecayLayer(this));
        addLayer(new BackLayer(this, context.getItemRenderer()));
    }

    @Override
    public void render(Turned entity, float entityYaw, float partialTick, PoseStack poseStack, MultiBufferSource buffer, int light) {
        model = TurnedSkins.get(entity).model() == PlayerSkin.Model.SLIM ? slim : wide;
        super.render(entity, entityYaw, partialTick, poseStack, buffer, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Turned entity) {
        return TurnedSkins.get(entity).texture();
    }

    @Override
    protected void scale(Turned entity, PoseStack poseStack, float partialTick) {
        poseStack.scale(0.9375F, 0.9375F, 0.9375F);
    }

    private static class BackLayer extends RenderLayer<Turned, TurnedModel> {
        private final ItemRenderer items;

        BackLayer(RenderLayerParent<Turned, TurnedModel> parent, ItemRenderer items) {
            super(parent);
            this.items = items;
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, Turned entity, float limbSwing, float limbSwingAmount,
                           float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            ItemStack back = entity.getBack();
            if (back.isEmpty()) {
                return;
            }
            pose.pushPose();
            getParentModel().body.translateAndRotate(pose);
            pose.translate(0.0F, 0.4F, 0.26F);
            pose.mulPose(Axis.YP.rotationDegrees(180.0F));
            pose.scale(0.7F, -0.7F, -0.7F);
            items.renderStatic(back, ItemDisplayContext.FIXED, light, OverlayTexture.NO_OVERLAY, pose, buffers, entity.level(), entity.getId());
            pose.popPose();
        }
    }

    private static class DecayLayer extends RenderLayer<Turned, TurnedModel> {
        DecayLayer(RenderLayerParent<Turned, TurnedModel> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack poseStack, MultiBufferSource buffer, int light, Turned entity, float limbSwing, float limbSwingAmount,
                           float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            getParentModel().renderOverlay(poseStack, buffer.getBuffer(RenderType.entityTranslucent(DECAY)), light,
                    LivingEntityRenderer.getOverlayCoords(entity, 0.0F));
        }
    }
}
