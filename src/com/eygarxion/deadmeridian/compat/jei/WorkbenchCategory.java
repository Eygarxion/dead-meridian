package com.eygarxion.deadmeridian.compat.jei;

import com.eygarxion.deadmeridian.crafting.WorkbenchRecipe;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.helpers.IGuiHelper;
import mezz.jei.api.recipe.IFocusGroup;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.recipe.category.IRecipeCategory;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.common.crafting.SizedIngredient;

import java.util.Arrays;

public class WorkbenchCategory implements IRecipeCategory<WorkbenchRecipe> {
    private static final int COLUMNS = 5;
    private final IDrawable icon;

    public WorkbenchCategory(IGuiHelper gui) {
        icon = gui.createDrawableItemStack(new ItemStack(ModBlocks.MILITARY_WORKBENCH.get()));
    }

    @Override
    public RecipeType<WorkbenchRecipe> getRecipeType() {
        return DeadMeridianJei.WORKBENCH;
    }

    @Override
    public Component getTitle() {
        return Component.translatable("block.deadmeridian.military_workbench");
    }

    @Override
    public int getWidth() {
        return 160;
    }

    @Override
    public int getHeight() {
        return 40;
    }

    @Override
    public IDrawable getIcon() {
        return icon;
    }

    @Override
    public void setRecipe(IRecipeLayoutBuilder builder, WorkbenchRecipe recipe, IFocusGroup focuses) {
        int i = 0;
        for (SizedIngredient need : recipe.ingredients()) {
            builder.addSlot(RecipeIngredientRole.INPUT, 2 + i % COLUMNS * 19, 2 + i / COLUMNS * 19).setStandardSlotBackground()
                    .addItemStacks(Arrays.asList(need.getItems()));
            i++;
        }
        builder.addSlot(RecipeIngredientRole.OUTPUT, 134, 12).setStandardSlotBackground().addItemStack(recipe.result());
    }

    @Override
    public void draw(WorkbenchRecipe recipe, IRecipeSlotsView slots, GuiGraphics graphics, double mouseX, double mouseY) {
        graphics.drawString(Minecraft.getInstance().font, "→", 110, 16, 0xFF555555, false);
    }
}
