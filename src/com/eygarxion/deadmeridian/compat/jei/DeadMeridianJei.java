package com.eygarxion.deadmeridian.compat.jei;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.crafting.WorkbenchRecipe;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModRecipes;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.registration.IRecipeCatalystRegistration;
import mezz.jei.api.registration.IRecipeCategoryRegistration;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.neoforged.fml.ModList;

@JeiPlugin
public class DeadMeridianJei implements IModPlugin {
    public static final RecipeType<WorkbenchRecipe> WORKBENCH = RecipeType.create(DeadMeridian.MOD_ID, "workbench", WorkbenchRecipe.class);

    @Override
    public ResourceLocation getPluginUid() {
        return DeadMeridian.id("jei");
    }

    @Override
    public void registerCategories(IRecipeCategoryRegistration registration) {
        registration.addRecipeCategories(new WorkbenchCategory(registration.getJeiHelpers().getGuiHelper()));
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        if (Minecraft.getInstance().level != null) {
            registration.addRecipes(WORKBENCH,
                    ModRecipes.workbench(Minecraft.getInstance().level.getRecipeManager()).stream().map(RecipeHolder::value).toList());
        }
        registration.addIngredientInfo(ModWeapons.KATANA.get(), Component.translatable("jei.deadmeridian.info.katana"));
        registration.addIngredientInfo(ModItems.HMG_BELT.get(), Component.translatable(ModList.get().isLoaded("tacz")
                ? "jei.deadmeridian.info.hmg_belt_tacz" : "jei.deadmeridian.info.hmg_belt"));
        registration.addIngredientInfo(ModItems.AA_SHELL.get(), Component.translatable("jei.deadmeridian.info.aa_shell"));
        registration.addIngredientInfo(ModItems.SCRAP_ROTOR.get(), Component.translatable("jei.deadmeridian.info.scrap_rotor"));
        registration.addIngredientInfo(ModItems.GYROCOPTER.get(), Component.translatable("jei.deadmeridian.info.aircraft"));
        registration.addIngredientInfo(ModItems.HUEY.get(), Component.translatable("jei.deadmeridian.info.aircraft"));
        registration.addIngredientInfo(ModItems.GASOLINE_CAN.get(), Component.translatable("jei.deadmeridian.info.aircraft_fuel"));
        registration.addIngredientInfo(ModItems.EMPTY_GASOLINE_CAN.get(), Component.translatable("jei.deadmeridian.info.empty_can"));
        registration.addIngredientInfo(ModItems.MOTORCYCLE.get(), Component.translatable("jei.deadmeridian.info.motorcycle"));
        registration.addIngredientInfo(ModBlocks.HMG_TURRET.get(), Component.translatable("jei.deadmeridian.info.turret"));
        registration.addIngredientInfo(ModBlocks.AA_GUN.get(), Component.translatable("jei.deadmeridian.info.turret"));
        registration.addIngredientInfo(ModItems.ENGAGEMENT_RING.get(), Component.translatable("jei.deadmeridian.info.ring"));
    }

    @Override
    public void registerRecipeCatalysts(IRecipeCatalystRegistration registration) {
        registration.addRecipeCatalyst(new ItemStack(ModBlocks.MILITARY_WORKBENCH.get()), WORKBENCH);
    }
}
