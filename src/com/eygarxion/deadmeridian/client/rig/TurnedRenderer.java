package com.eygarxion.deadmeridian.client.rig;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.client.render.TurnedSkins;
import com.eygarxion.deadmeridian.entity.Turned;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Wears the skin of the player it was, with rot painted over it. */
public final class TurnedRenderer extends MobRenderer<Turned, RigModel<Turned>> {
    private static final ResourceLocation DECAY = DeadMeridian.id("textures/entity/turned_decay.png");
    private static final int ROT_TINT = 0xFF9DC48A;

    private final RigModel<Turned> wide;
    private final RigModel<Turned> slim;

    public TurnedRenderer(EntityRendererProvider.Context context) {
        super(context, body(context.getResourceManager(), "turned"), 0.5F);
        wide = model;
        slim = body(context.getResourceManager(), "turned_slim");
        addLayer(new Decay());
        addLayer(new Back(context.getItemRenderer()));
    }

    private static RigModel<Turned> body(ResourceManager manager, String name) {
        return new RigModel<>(RigLoader.bare(manager, name, "turned"), ROT_TINT, (mob, cue) -> {
        });
    }

    @Override
    public void render(Turned mob, float yaw, float partial, PoseStack stack, MultiBufferSource buffers, int light) {
        model = TurnedSkins.get(mob).model() == PlayerSkin.Model.SLIM ? slim : wide;
        super.render(mob, yaw, partial, stack, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(Turned mob) {
        return TurnedSkins.get(mob).texture();
    }

    @Override
    protected void scale(Turned mob, PoseStack stack, float partial) {
        float scale = model.rig.scale;
        stack.scale(scale, scale, scale);
    }

    @Override
    protected float getFlipDegrees(Turned mob) {
        return 0.0F;
    }

    private final class Decay extends RenderLayer<Turned, RigModel<Turned>> {
        private Decay() {
            super(TurnedRenderer.this);
        }

        @Override
        public void render(PoseStack stack, MultiBufferSource buffers, int light, Turned mob, float limbSwing, float limbSwingAmount,
                           float partial, float ageInTicks, float netHeadYaw, float headPitch) {
            if (!mob.isInvisible()) {
                model.draw(stack, buffers.getBuffer(RenderType.entityTranslucent(DECAY)), light, getOverlayCoords(mob, 0.0F), 0xFFFFFFFF, false);
            }
        }
    }

    /** The backpack it still carries. */
    private final class Back extends RenderLayer<Turned, RigModel<Turned>> {
        private final ItemRenderer items;

        private Back(ItemRenderer items) {
            super(TurnedRenderer.this);
            this.items = items;
        }

        @Override
        public void render(PoseStack stack, MultiBufferSource buffers, int light, Turned mob, float limbSwing, float limbSwingAmount,
                           float partial, float ageInTicks, float netHeadYaw, float headPitch) {
            ItemStack back = mob.getBack();
            if (back.isEmpty()) {
                return;
            }
            stack.pushPose();
            model.follow(stack, model.rig.bones.find("chest"));
            stack.translate(0.0F, -0.4F, 2.6F);
            stack.scale(11.2F, 11.2F, 11.2F);
            items.renderStatic(back, ItemDisplayContext.FIXED, light, OverlayTexture.NO_OVERLAY, stack, buffers, mob.level(), mob.getId());
            stack.popPose();
        }
    }
}
