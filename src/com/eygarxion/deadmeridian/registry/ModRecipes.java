package com.eygarxion.deadmeridian.registry;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.crafting.WorkbenchRecipe;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeManager;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.Comparator;
import java.util.List;

public final class ModRecipes {
    public static final DeferredRegister<RecipeType<?>> TYPES = DeferredRegister.create(Registries.RECIPE_TYPE, DeadMeridian.MOD_ID);
    public static final DeferredRegister<RecipeSerializer<?>> SERIALIZERS = DeferredRegister.create(Registries.RECIPE_SERIALIZER,
            DeadMeridian.MOD_ID);

    public static final DeferredHolder<RecipeType<?>, RecipeType<WorkbenchRecipe>> WORKBENCH = TYPES.register("workbench",
            () -> RecipeType.simple(DeadMeridian.id("workbench")));
    public static final DeferredHolder<RecipeSerializer<?>, RecipeSerializer<WorkbenchRecipe>> WORKBENCH_SERIALIZER = SERIALIZERS.register("workbench",
            WorkbenchRecipe.Serializer::new);

    private ModRecipes() {
    }

    public static List<RecipeHolder<WorkbenchRecipe>> workbench(RecipeManager manager) {
        return manager.getAllRecipesFor(WORKBENCH.get()).stream()
                .sorted(Comparator.comparing((RecipeHolder<WorkbenchRecipe> h) -> h.value().group()).thenComparing(h -> h.id().toString()))
                .toList();
    }
}
