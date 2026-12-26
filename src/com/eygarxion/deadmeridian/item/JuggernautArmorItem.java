package com.eygarxion.deadmeridian.item;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.google.common.base.Suppliers;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;

import java.util.List;
import java.util.function.Supplier;

public class JuggernautArmorItem extends OutfitArmorItem {
    public static final String SET = "juggernaut";
    private final double penalty;
    private final Supplier<ItemAttributeModifiers> modifiers;

    public JuggernautArmorItem(Holder<ArmorMaterial> material, Type type, Properties properties) {
        super(material, type, SET, properties);
        this.penalty = penalty(type);
        this.modifiers = Suppliers.memoize(() -> {
            ItemAttributeModifiers.Builder builder = ItemAttributeModifiers.builder();
            for (ItemAttributeModifiers.Entry entry : super.getDefaultAttributeModifiers().modifiers()) {
                builder.add(entry.attribute(), entry.modifier(), entry.slot());
            }
            builder.add(Attributes.MOVEMENT_SPEED, new AttributeModifier(DeadMeridian.id("juggernaut_" + type.getName()), -penalty,
                    AttributeModifier.Operation.ADD_MULTIPLIED_BASE), EquipmentSlotGroup.bySlot(type.getSlot()));
            return builder.build();
        });
    }

    public static double penalty(Type type) {
        return switch (type) {
            case HELMET -> 0.03;
            case CHESTPLATE -> 0.10;
            case LEGGINGS -> 0.08;
            default -> 0.04;
        };
    }

    public static double mobility(LivingEntity entity) {
        double factor = 1.0;
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            if (slot.getType() == EquipmentSlot.Type.HUMANOID_ARMOR && entity.getItemBySlot(slot).getItem() instanceof JuggernautArmorItem armor) {
                factor -= armor.penalty;
            }
        }
        return factor;
    }

    @Override
    public ItemAttributeModifiers getDefaultAttributeModifiers() {
        return modifiers.get();
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.deadmeridian.juggernaut").withStyle(ChatFormatting.GRAY));
    }
}
