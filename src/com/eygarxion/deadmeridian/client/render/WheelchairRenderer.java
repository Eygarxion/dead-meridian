package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.block.DecorBlock;
import com.eygarxion.deadmeridian.entity.Wheelchair;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.model.data.ModelData;


public class WheelchairRenderer extends EntityRenderer<Wheelchair> {
    public WheelchairRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.shadowRadius = 0.4F;
    }

    @Override
    public void render(Wheelchair chair, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        pose.pushPose();
        float yaw = Mth.rotLerp(partialTick, chair.yRotO, chair.getYRot());
        pose.mulPose(Axis.YP.rotationDegrees(180.0F - yaw));
        pose.translate(-0.5, 0.0, -0.5);
        Minecraft.getInstance().getBlockRenderer().renderSingleBlock(ModBlocks.WHEELCHAIR.get().defaultBlockState().setValue(DecorBlock.FACING, Direction.NORTH),
                pose, buffers, light, OverlayTexture.NO_OVERLAY, ModelData.EMPTY, RenderType.cutout());
        pose.popPose();
        super.render(chair, entityYaw, partialTick, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Wheelchair chair) {
        return TextureAtlas.LOCATION_BLOCKS;
    }
}
