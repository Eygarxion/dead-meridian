package com.eygarxion.deadmeridian.client;

import com.eygarxion.deadmeridian.client.model.armor.OutfitModel;
import com.eygarxion.deadmeridian.client.model.armor.OutfitModels;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;


public final class FirstPersonArmor {
    private static final float LAYER_SCALE = 1.0F - 1.0F / 4096.0F;

    private FirstPersonArmor() {
    }

    public static void lift(PoseStack pose) {
        pose.pushPose();
        pose.last().pose().scaleLocal(LAYER_SCALE);
    }

    public static void render(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, ModelPart bodyArm, boolean right) {
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        if (!(chest.getItem() instanceof OutfitArmorItem item)) {
            return;
        }
        OutfitModel armor = OutfitModels.of(item.outfit(), EquipmentSlot.CHEST);
        ModelPart arm = right ? armor.rightArm : armor.leftArm;
        arm.copyFrom(bodyArm);
        arm.visible = true;
        lift(pose);
        armor.piece(arm, pose, buffers.getBuffer(RenderType.entityCutoutNoCull(item.getArmorTexture(chest, player, EquipmentSlot.CHEST, null, false))),
                light, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF);
        pose.popPose();
    }
}
