package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.block.WallWritingBlock;
import com.eygarxion.deadmeridian.block.WallWritingBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;


public class WallWritingRenderer implements BlockEntityRenderer<WallWritingBlockEntity> {
    private static final float HALF_WIDTH = 1.5F;
    private static final float HALF_HEIGHT = 0.75F;

    public WallWritingRenderer(BlockEntityRendererProvider.Context context) {
    }

    @Override
    public void render(WallWritingBlockEntity entity, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        BlockState state = entity.getBlockState();
        if (!(state.getBlock() instanceof WallWritingBlock block)) {
            return;
        }
        Direction facing = state.getValue(HorizontalDirectionalBlock.FACING);
        VertexConsumer consumer = buffers.getBuffer(RenderType.entityTranslucent(texture(block.text())));
        pose.pushPose();
        pose.translate(0.5, 1.0, 0.5);
        pose.mulPose(Axis.YP.rotationDegrees(-facing.toYRot()));
        pose.translate(0.0, 0.0, -0.485);
        PoseStack.Pose last = pose.last();
        vertex(consumer, last, -HALF_WIDTH, -HALF_HEIGHT, 0.0F, 1.0F, light);
        vertex(consumer, last, HALF_WIDTH, -HALF_HEIGHT, 1.0F, 1.0F, light);
        vertex(consumer, last, HALF_WIDTH, HALF_HEIGHT, 1.0F, 0.0F, light);
        vertex(consumer, last, -HALF_WIDTH, HALF_HEIGHT, 0.0F, 0.0F, light);
        pose.popPose();
    }

    private static ResourceLocation texture(String text) {
        String lang = Minecraft.getInstance().getLanguageManager().getSelected().startsWith("tr") ? "tr" : "en";
        return ResourceLocation.fromNamespaceAndPath(DeadMeridian.MOD_ID, "textures/block/writing/" + text + "_" + lang + ".png");
    }

    private static void vertex(VertexConsumer consumer, PoseStack.Pose pose, float x, float y, float u, float v, int light) {
        consumer.addVertex(pose.pose(), x, y, 0.0F).setColor(255, 255, 255, 255).setUv(u, v)
                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(pose, 0.0F, 0.0F, 1.0F);
    }

    @Override
    public AABB getRenderBoundingBox(WallWritingBlockEntity entity) {
        return new AABB(entity.getBlockPos()).inflate(1.6).expandTowards(0, 1, 0);
    }
}
