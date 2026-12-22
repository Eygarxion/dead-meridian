package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.entity.HurledBlock;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.InventoryMenu;


public class HurledBlockRenderer extends EntityRenderer<HurledBlock> {
    private final BlockRenderDispatcher blocks;

    public HurledBlockRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.blocks = context.getBlockRenderDispatcher();
        this.shadowRadius = 0.5F;
    }

    @Override
    public void render(HurledBlock entity, float entityYaw, float partialTick, PoseStack poseStack, MultiBufferSource buffer, int light) {
        float spin = (entity.tickCount + partialTick) * 18.0F;
        poseStack.pushPose();
        poseStack.translate(0.0F, 0.5F, 0.0F);
        poseStack.mulPose(Axis.XP.rotationDegrees(spin));
        poseStack.mulPose(Axis.ZP.rotationDegrees(spin * 0.6F));
        poseStack.translate(-0.5F, -0.5F, -0.5F);
        blocks.renderSingleBlock(entity.getBlockState(), poseStack, buffer, light, OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
        super.render(entity, entityYaw, partialTick, poseStack, buffer, light);
    }

    @Override
    public ResourceLocation getTextureLocation(HurledBlock entity) {
        return InventoryMenu.BLOCK_ATLAS;
    }
}
