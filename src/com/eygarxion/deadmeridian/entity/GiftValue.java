package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.compat.BanditGuns;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.neoforged.fml.ModList;

public final class GiftValue {
    private static final boolean TACZ = ModList.get().isLoaded("tacz");

    private GiftValue() {
    }

    private static ResourceLocation id(ItemStack stack) {
        return BuiltInRegistries.ITEM.getKey(stack.getItem());
    }

    public static boolean gun(ItemStack stack) {
        return TACZ && id(stack).getNamespace().equals("tacz") && BanditGuns.id(stack) != null;
    }

    public static boolean wholeStack(ItemStack stack) {
        ResourceLocation id = id(stack);
        return id.getNamespace().equals("tacz") && id.getPath().contains("ammo") || stack.is(Items.ARROW);
    }

    public static double damage(ItemStack stack) {
        ItemAttributeModifiers modifiers = stack.getOrDefault(DataComponents.ATTRIBUTE_MODIFIERS, ItemAttributeModifiers.EMPTY);
        double total = 0.0;
        for (ItemAttributeModifiers.Entry entry : modifiers.modifiers()) {
            if (entry.attribute().is(Attributes.ATTACK_DAMAGE) && entry.slot() == EquipmentSlotGroup.MAINHAND) {
                total += entry.modifier().amount();
            }
        }
        return total;
    }

    public static int style(ItemStack stack) {
        if (stack.isEmpty()) {
            return Survivor.UNARMED;
        }
        if (gun(stack)) {
            return BanditGuns.pistol(BanditGuns.id(stack)) ? Survivor.PISTOL : Survivor.RIFLE;
        }
        return damage(stack) >= 2.5 ? Survivor.MELEE : Survivor.UNARMED;
    }

    public static boolean weapon(ItemStack stack) {
        return style(stack) != Survivor.UNARMED || throwable(stack);
    }

    private static boolean throwable(ItemStack stack) {
        return stack.is(ModWeapons.GRENADE.get()) || stack.is(ModWeapons.PIPE_BOMB.get()) || stack.is(ModWeapons.MOLOTOV.get())
                || stack.is(ModWeapons.SMOKE_GRENADE.get());
    }

    public static int of(ItemStack stack, int trust) {
        if (gun(stack)) {
            return style(stack) == Survivor.RIFLE ? 160 : 140;
        }
        if (wholeStack(stack)) {
            return 30;
        }
        if (throwable(stack)) {
            return 35;
        }
        if (stack.is(ModItems.ANTIDOTE.get())) {
            return 80;
        }
        if (stack.is(ModItems.FIRST_AID_KIT.get())) {
            return 45;
        }
        if (stack.is(ModItems.PAINKILLERS.get()) || stack.is(ModItems.IODINE_PILLS.get())) {
            return 25;
        }
        if (stack.is(ModItems.BANDAGE.get())) {
            return 18;
        }
        if (stack.is(ModItems.ENERGY_DRINK.get())) {
            return 12;
        }
        if (ModItems.SEALED_CANS.stream().anyMatch(h -> stack.is(h.get()))) {
            return 16;
        }
        if (stack.is(Items.ROTTEN_FLESH) || stack.is(Items.SPIDER_EYE) || stack.is(Items.POISONOUS_POTATO) || stack.is(Items.BONE)) {
            return -10;
        }
        if (stack.is(Items.GOLDEN_APPLE) || stack.is(Items.ENCHANTED_GOLDEN_APPLE)) {
            return 50;
        }
        FoodProperties food = stack.get(DataComponents.FOOD);
        if (food != null) {
            return Math.min(20, food.nutrition() * 2);
        }
        int rare = switch (stack.getRarity()) {
            case EPIC -> 90;
            case RARE -> 50;
            case UNCOMMON -> 18;
            default -> 0;
        } + (stack.isEnchanted() ? 25 : 0);
        if (style(stack) == Survivor.MELEE) {
            return (int) Math.round(15 + damage(stack) * 5 + Math.min(40, stack.getMaxDamage() / 40)) + rare;
        }
        if (stack.getItem() instanceof ArmorItem armor) {
            return (int) Math.round(12 + armor.getDefense() * 6 + armor.getToughness() * 8) + rare;
        }
        if (stack.is(Items.NETHERITE_INGOT) || stack.is(Items.NETHERITE_SCRAP)) {
            return 70;
        }
        if (rare > 0) {
            return rare;
        }
        if (stack.is(ItemTags.FLOWERS)) {
            return trust >= Survivor.TIERS[2] ? 14 : 4;
        }
        if (stack.is(Items.DIAMOND)) {
            return 20;
        }
        if (stack.is(Items.EMERALD) || stack.is(Items.GOLD_INGOT)) {
            return 8;
        }
        if (stack.is(Items.IRON_INGOT)) {
            return 5;
        }
        return 1;
    }
}
