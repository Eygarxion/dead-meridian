package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.DeadMeridian;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

public class OutfitArmorItem extends ArmorItem {
    private final String outfit;

    public OutfitArmorItem(Holder<ArmorMaterial> material, Type type, String outfit, Properties properties) {
        super(material, type, properties);
        this.outfit = outfit;
    }

    public String outfit() {
        return outfit;
    }

    @Override
    public ResourceLocation getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, ArmorMaterial.Layer layer, boolean innerModel) {
        return DeadMeridian.id("textures/models/armor/" + outfit + ".png");
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        if (outfit.equals("hazmat") || outfit.equals("firefighter")) {
            tooltip.add(Component.translatable("tooltip.deadmeridian." + outfit).withStyle(ChatFormatting.GRAY));
        }
    }

    public static int piecesWorn(LivingEntity entity, String outfit) {
        int count = 0;
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            if (slot.getType() == EquipmentSlot.Type.HUMANOID_ARMOR
                    && entity.getItemBySlot(slot).getItem() instanceof OutfitArmorItem armor && armor.outfit.equals(outfit)) {
                count++;
            }
        }
        return count;
    }

    public static boolean fullSet(LivingEntity entity, String outfit) {
        return piecesWorn(entity, outfit) == 4;
    }
}
