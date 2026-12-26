package com.eygarxion.deadmeridian.crafting;

import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.function.Supplier;

public enum RecipeCategory {
    ALL("all", () -> new ItemStack(Items.CRAFTING_TABLE)),
    MELEE("melee", () -> new ItemStack(ModWeapons.FIRE_AXE.get())),
    ARMOR("armor", () -> new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("deadmeridian", "desert_chestplate")))),
    MEDICAL("medical", () -> new ItemStack(ModItems.FIRST_AID_KIT.get())),
    EQUIPMENT("equipment", () -> new ItemStack(ModWeapons.GRENADE.get())),
    MATERIALS("materials", () -> new ItemStack(ModItems.KEVLAR_FABRIC.get())),
    UPGRADES("upgrades", () -> new ItemStack(Items.SMITHING_TABLE));

    private final String key;
    private final Supplier<ItemStack> icon;

    RecipeCategory(String key, Supplier<ItemStack> icon) {
        this.key = key;
        this.icon = icon;
    }

    public String key() {
        return "gui.deadmeridian.workbench.category." + key;
    }

    public ItemStack icon() {
        return icon.get();
    }

    public boolean includes(RecipeCategory category) {
        return this == ALL || this == category;
    }

    public static RecipeCategory of(String group) {
        if (group.startsWith("c_melee")) {
            return MELEE;
        }
        if (group.startsWith("b_armor")) {
            return ARMOR;
        }
        if (group.startsWith("g_medical")) {
            return MEDICAL;
        }
        if (group.startsWith("a_materials")) {
            return MATERIALS;
        }
        if (group.startsWith("u_")) {
            return UPGRADES;
        }
        return EQUIPMENT;
    }
}
