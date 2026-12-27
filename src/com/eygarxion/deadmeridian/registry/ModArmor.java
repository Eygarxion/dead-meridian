package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.item.JuggernautArmorItem;
import com.eygarxion.deadmeridian.item.OutfitArmorItem;
import net.minecraft.Util;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.function.Supplier;

public final class ModArmor {
    public static final DeferredRegister<ArmorMaterial> MATERIALS = DeferredRegister.create(Registries.ARMOR_MATERIAL, DeadMeridian.MOD_ID);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, DeadMeridian.MOD_ID);
    public static final List<DeferredHolder<Item, OutfitArmorItem>> PIECES = new ArrayList<>();

    private static final Supplier<Ingredient> LEATHER = () -> Ingredient.of(Items.LEATHER);
    private static final Supplier<Ingredient> IRON = () -> Ingredient.of(Items.IRON_INGOT);
    private static final Supplier<Ingredient> LEAVES = () -> Ingredient.of(ItemTags.LEAVES);
    private static final Supplier<Ingredient> FLESH = () -> Ingredient.of(Items.ROTTEN_FLESH);

    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> POLICE = material("police", 2, 5, 4, 1, 0.0F, 0.0F, 12,
            SoundEvents.ARMOR_EQUIP_LEATHER, LEATHER);
    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> FIREFIGHTER = material("firefighter", 2, 5, 4, 2, 0.0F, 0.0F, 12,
            SoundEvents.ARMOR_EQUIP_LEATHER, LEATHER);
    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> HAZMAT = material("hazmat", 2, 6, 5, 2, 0.5F, 0.0F, 12,
            SoundEvents.ARMOR_EQUIP_LEATHER, LEATHER);
    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> CAMOUFLAGE = material("camouflage", 1, 3, 2, 1, 0.0F, 0.0F, 15,
            SoundEvents.ARMOR_EQUIP_LEATHER, LEAVES);
    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> GORE = material("gore", 1, 3, 2, 1, 0.0F, 0.0F, 15,
            SoundEvents.ARMOR_EQUIP_LEATHER, FLESH);
    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> MILITARY = material("military", 3, 8, 6, 3, 3.5F, 0.1F, 15,
            SoundEvents.ARMOR_EQUIP_IRON, IRON);
    public static final DeferredHolder<ArmorMaterial, ArmorMaterial> JUGGERNAUT = material("juggernaut", 4, 9, 7, 4, 5.0F, 0.175F, 8,
            SoundEvents.ARMOR_EQUIP_NETHERITE, () -> Ingredient.of(ModItems.BALLISTIC_PLATE.get()));

    static {
        outfit("police", POLICE, 15);
        outfit("firefighter", FIREFIGHTER, 18);
        outfit("hazmat", HAZMAT, 20);
        outfit("camouflage", CAMOUFLAGE, 10);
        outfit("gore", GORE, 10);
        outfit("desert", MILITARY, 40);
        outfit("forest", MILITARY, 40);
        outfit("night", MILITARY, 40);
        for (ArmorItem.Type type : List.of(ArmorItem.Type.HELMET, ArmorItem.Type.CHESTPLATE, ArmorItem.Type.LEGGINGS, ArmorItem.Type.BOOTS)) {
            PIECES.add(ITEMS.register("juggernaut_" + type.getName(), () -> new JuggernautArmorItem(JUGGERNAUT, type,
                    new Item.Properties().durability(type.getDurability(50)))));
        }
    }

    private ModArmor() {
    }

    private static DeferredHolder<ArmorMaterial, ArmorMaterial> material(String name, int helmet, int chest, int legs, int boots, float toughness,
            float knockbackResistance, int enchantment, Holder<SoundEvent> sound, Supplier<Ingredient> repair) {
        return MATERIALS.register(name, () -> new ArmorMaterial(Util.make(new EnumMap<>(ArmorItem.Type.class), map -> {
            map.put(ArmorItem.Type.HELMET, helmet);
            map.put(ArmorItem.Type.CHESTPLATE, chest);
            map.put(ArmorItem.Type.LEGGINGS, legs);
            map.put(ArmorItem.Type.BOOTS, boots);
            map.put(ArmorItem.Type.BODY, chest);
        }), enchantment, sound, repair, List.of(new ArmorMaterial.Layer(DeadMeridian.id(name))), toughness, knockbackResistance));
    }

    private static void outfit(String name, Holder<ArmorMaterial> material, int durability) {
        for (ArmorItem.Type type : List.of(ArmorItem.Type.HELMET, ArmorItem.Type.CHESTPLATE, ArmorItem.Type.LEGGINGS, ArmorItem.Type.BOOTS)) {
            PIECES.add(ITEMS.register(name + "_" + type.getName(), () -> new OutfitArmorItem(material, type, name,
                    new Item.Properties().durability(type.getDurability(durability)))));
        }
    }
}
