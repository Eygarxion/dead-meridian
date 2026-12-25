package com.eygarxion.deadmeridian.client.render;

import com.eygarxion.deadmeridian.client.rig.AbominationRig;
import com.eygarxion.deadmeridian.client.rig.RigModel;
import com.eygarxion.deadmeridian.client.rig.RigRenderer;
import com.eygarxion.deadmeridian.entity.Abomination;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Quaternionf;
import org.joml.Vector3f;

public class AbominationRenderer extends RigRenderer<Abomination> {
    public AbominationRenderer(EntityRendererProvider.Context context) {
        super(context, "abomination", 1.4F, (mob, cue) -> cue.action = mob.getAction());
        addLayer(new HeldBlockLayer(this, context.getBlockRenderDispatcher()));
    }

    private static class HeldBlockLayer extends RenderLayer<Abomination, RigModel<Abomination>> {
        private final BlockRenderDispatcher blocks;

        HeldBlockLayer(RenderLayerParent<Abomination, RigModel<Abomination>> parent, BlockRenderDispatcher blocks) {
            super(parent);
            this.blocks = blocks;
        }

        @Override
        public void render(PoseStack stack, MultiBufferSource buffer, int light, Abomination entity, float limbSwing, float limbSwingAmount,
                           float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
            BlockState state = entity.getHeldBlock().orElse(null);
            if (state == null || !(getParentModel().rig instanceof AbominationRig rig)) {
                return;
            }
            Vector3f at = rig.load(new Vector3f()).div(16.0F);
            stack.pushPose();
            stack.translate(0.0F, 1.501F, 0.0F);
            stack.scale(-1.0F, -1.0F, 1.0F);
            stack.translate(at.x, at.y, at.z);
            stack.mulPose(rig.tilt(new Quaternionf()));
            float full = 1.0F / rig.scale;
            stack.scale(full, full, full);
            stack.translate(-0.5F, -0.4F, -0.5F);
            blocks.renderSingleBlock(state, stack, buffer, light, OverlayTexture.NO_OVERLAY);
            stack.popPose();
        }
    }
}
