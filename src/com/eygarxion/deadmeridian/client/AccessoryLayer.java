package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.accessory.AccessorySlots;
import com.eygarxion.deadmeridian.client.model.armor.OutfitModels;
import com.eygarxion.deadmeridian.client.render.Bend;
import com.eygarxion.deadmeridian.item.JuggernautArmorItem;
import com.eygarxion.deadmeridian.item.NightVisionGogglesItem;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.PlayerSkin;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

public class AccessoryLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    public static final ModelResourceLocation GOGGLES_UP = ModelResourceLocation.standalone(DeadMeridian.id("block/worn/night_vision_up"));
    public static final ModelResourceLocation GOGGLES_DOWN = ModelResourceLocation.standalone(DeadMeridian.id("block/worn/night_vision_down"));
    public static final ModelResourceLocation GEIGER = ModelResourceLocation.standalone(DeadMeridian.id("block/worn/geiger_counter"));
    public static final ModelResourceLocation SENSOR = ModelResourceLocation.standalone(DeadMeridian.id("block/worn/motion_sensor"));
    public static final ModelResourceLocation RADIO = ModelResourceLocation.standalone(DeadMeridian.id("block/worn/military_radio"));
    public static final ModelResourceLocation GUARD = ModelResourceLocation.standalone(DeadMeridian.id("block/worn/bite_guard"));

    public AccessoryLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        if (player.isInvisible()) {
            return;
        }
        AccessorySlots slots = player.getData(ModAttachments.ACCESSORIES);
        ItemStack goggles = slots.find(ModItems.NIGHT_VISION_GOGGLES.get());
        if (!goggles.isEmpty() && player.getId() != AccessoryClient.hiddenHead) {
            draw(pose, buffers, light, goggles, getParentModel().head, NightVisionGogglesItem.isDown(goggles) ? GOGGLES_DOWN : GOGGLES_UP, 0.0F,
                    -4.0F, 0.0F);
        }
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        ItemStack geiger = slots.find(ModItems.GEIGER_COUNTER.get());
        if (!geiger.isEmpty() && !AccessoryClient.hiddenBody) {
            draw(pose, buffers, light, geiger, getParentModel().body, GEIGER, 2.2F, 3.4F, front(chest, 1.2F, 3.2F, 1.0F, 5.0F));
        }
        ItemStack sensor = slots.find(ModItems.MOTION_SENSOR.get());
        if (!sensor.isEmpty() && !AccessoryClient.hiddenBody) {
            draw(pose, buffers, light, sensor, getParentModel().body, SENSOR, 2.0F, 3.6F, front(chest, 1.0F, 3.0F, 1.0F, 5.0F));
        }
        ItemStack radio = slots.find(ModItems.MILITARY_RADIO.get());
        if (!radio.isEmpty() && !AccessoryClient.hiddenBody) {
            draw(pose, buffers, light, radio, getParentModel().body, RADIO, 2.5F, 8.4F, front(chest, 1.4F, 3.6F, 6.0F, 11.0F));
        }
        ItemStack guard = slots.getStackInSlot(AccessorySlots.ARM);
        if (guard.is(ModItems.BITE_GUARD.get())) {
            boolean slim = player.getSkin().model() == PlayerSkin.Model.SLIM;
            boolean bulky = chest.getItem() instanceof JuggernautArmorItem;
            float grow = bulky ? 1.2F : 1.0F;
            draw(pose, buffers, light, guard, getParentModel().leftArm, GUARD, slim && !bulky ? 0.5F : 1.0F, 5.6F, 0.0F,
                    slim && !bulky ? 0.84F : grow, grow);
        }
    }

    private static float front(ItemStack chest, float x0, float x1, float y0, float y1) {
        if (chest.getItem() instanceof OutfitArmorItem outfit) {
            return OutfitModels.of(outfit.outfit(), EquipmentSlot.CHEST).front(x0, x1, y0, y1) + 0.3F;
        }
        return chest.getItem() instanceof ArmorItem ? -2.8F : -2.2F;
    }

    private static void draw(PoseStack pose, MultiBufferSource buffers, int light, ItemStack stack, ModelPart part, ModelResourceLocation model,
                             float x, float y, float z) {
        draw(pose, buffers, light, stack, part, model, x, y, z, 1.0F, 1.0F);
    }

    private static void draw(PoseStack pose, MultiBufferSource buffers, int light, ItemStack stack, ModelPart part, ModelResourceLocation model,
                             float x, float y, float z, float width, float depth) {
        Minecraft minecraft = Minecraft.getInstance();
        pose.pushPose();
        part.translateAndRotate(pose);
        Bend.follow(part, pose, y);
        pose.translate(x / 16.0F, y / 16.0F, z / 16.0F);
        pose.mulPose(Axis.YP.rotationDegrees(180.0F));
        pose.scale(width, -1.0F, -depth);
        minecraft.getItemRenderer().render(stack, ItemDisplayContext.NONE, false, pose, buffers, light, OverlayTexture.NO_OVERLAY,
                minecraft.getModelManager().getModel(model));
        pose.popPose();
    }
}
