package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.model.AbominationModel;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.level.block.state.BlockState;


public class AbominationRenderer extends ZombieTypeRenderer<Abomination, AbominationModel> {
    public AbominationRenderer(EntityRendererProvider.Context context) {
        super(context, new AbominationModel(context.bakeLayer(AbominationModel.LAYER)), 1.4F, "abomination", 1.45F);
        addLayer(new HeldBlockLayer(this, context.getBlockRenderDispatcher()));
    }

    private static class HeldBlockLayer extends RenderLayer<Abomination, AbominationModel> {
        private final BlockRenderDispatcher blocks;

        HeldBlockLayer(RenderLayerParent<Abomination, AbominationModel> parent, BlockRenderDispatcher blocks) {
            super(parent);
            this.blocks = blocks;
        }

        @Override
        public void render(PoseStack poseStack, MultiBufferSource buffer, int light, Abomination entity, float limbSwing, float limbSwingAmount,
                           float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            BlockState state = entity.getHeldBlock().orElse(null);
            if (state == null) {
                return;
            }
            poseStack.pushPose();
            getParentModel().translateToRightHand(poseStack);
            poseStack.translate(0.42F, 0.62F, 0.0F);
            poseStack.mulPose(Axis.XP.rotationDegrees(180.0F));
            poseStack.translate(-0.5F, -0.5F, -0.5F);
            blocks.renderSingleBlock(state, poseStack, buffer, light, OverlayTexture.NO_OVERLAY);
            poseStack.popPose();
        }
    }
}
