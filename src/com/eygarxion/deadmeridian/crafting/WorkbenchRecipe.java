package com.eygarxion.deadmeridian.crafting;

import com.eygarxion.deadmeridian.registry.ModRecipes;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeInput;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.common.crafting.SizedIngredient;

import java.util.ArrayList;
import java.util.List;

public record WorkbenchRecipe(String group, List<SizedIngredient> ingredients, ItemStack result) implements Recipe<RecipeInput> {
    public static final MapCodec<WorkbenchRecipe> CODEC = RecordCodecBuilder.mapCodec(instance -> instance.group(
            Codec.STRING.optionalFieldOf("group", "").forGetter(WorkbenchRecipe::group),
            SizedIngredient.FLAT_CODEC.listOf().fieldOf("ingredients").forGetter(WorkbenchRecipe::ingredients),
            ItemStack.STRICT_CODEC.fieldOf("result").forGetter(WorkbenchRecipe::result)
    ).apply(instance, WorkbenchRecipe::new));
    public static final StreamCodec<RegistryFriendlyByteBuf, WorkbenchRecipe> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.STRING_UTF8, WorkbenchRecipe::group,
            SizedIngredient.STREAM_CODEC.apply(ByteBufCodecs.list()), WorkbenchRecipe::ingredients,
            ItemStack.STREAM_CODEC, WorkbenchRecipe::result,
            WorkbenchRecipe::new);

    @Override
    public boolean matches(RecipeInput input, Level level) {
        return false;
    }

    @Override
    public ItemStack assemble(RecipeInput input, HolderLookup.Provider registries) {
        return result.copy();
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return true;
    }

    @Override
    public ItemStack getResultItem(HolderLookup.Provider registries) {
        return result;
    }

    @Override
    public NonNullList<Ingredient> getIngredients() {
        NonNullList<Ingredient> shown = NonNullList.create();
        ingredients.forEach(i -> shown.add(i.ingredient()));
        return shown;
    }

    @Override
    public boolean isSpecial() {
        return true;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return ModRecipes.WORKBENCH_SERIALIZER.get();
    }

    @Override
    public RecipeType<?> getType() {
        return ModRecipes.WORKBENCH.get();
    }

    public static int count(Container container, int from, int to, SizedIngredient need) {
        int have = 0;
        for (int i = from; i < to; i++) {
            ItemStack stack = container.getItem(i);
            if (!stack.isEmpty() && need.ingredient().test(stack)) {
                have += stack.getCount();
            }
        }
        return have;
    }

    public static int count(Inventory inventory, SizedIngredient need) {
        return count(inventory, 0, inventory.items.size(), need) + count(inventory, inventory.getContainerSize() - 1, inventory.getContainerSize(),
                need);
    }

    public boolean matches(Container input) {
        for (SizedIngredient need : ingredients) {
            if (count(input, 0, input.getContainerSize(), need) < need.count()) {
                return false;
            }
        }
        return true;
    }

    public boolean reachable(Container input, Inventory inventory) {
        for (SizedIngredient need : ingredients) {
            if (count(input, 0, input.getContainerSize(), need) + count(inventory, need) < need.count()) {
                return false;
            }
        }
        return true;
    }

    public boolean oversized() {
        return ingredients.size() > WorkbenchBlockEntity.INPUTS;
    }

    public boolean ready(Container input, Inventory inventory) {
        return oversized() ? reachable(input, inventory) : matches(input);
    }

    public List<ItemStack> gather(Container input, Inventory inventory) {
        List<ItemStack> taken = new ArrayList<>();
        for (SizedIngredient need : ingredients) {
            int left = take(input, 0, input.getContainerSize(), need, need.count(), taken);
            left = take(inventory, 0, inventory.items.size(), need, left, taken);
            take(inventory, inventory.getContainerSize() - 1, inventory.getContainerSize(), need, left, taken);
        }
        return taken;
    }

    private static int take(Container container, int from, int to, SizedIngredient need, int left, List<ItemStack> taken) {
        for (int i = from; i < to && left > 0; i++) {
            if (need.ingredient().test(container.getItem(i))) {
                ItemStack stack = container.removeItem(i, left);
                left -= stack.getCount();
                taken.add(stack);
            }
        }
        return left;
    }

    public List<ItemStack> consume(Container input) {
        List<ItemStack> spare = new ArrayList<>();
        for (SizedIngredient need : ingredients) {
            int left = need.count();
            for (int i = 0; i < input.getContainerSize() && left > 0; i++) {
                ItemStack stack = input.getItem(i);
                if (!stack.isEmpty() && need.ingredient().test(stack)) {
                    int take = Math.min(left, stack.getCount());
                    ItemStack remainder = stack.getCraftingRemainingItem();
                    stack.shrink(take);
                    left -= take;
                    if (!remainder.isEmpty()) {
                        remainder.setCount(take);
                        if (stack.isEmpty()) {
                            input.setItem(i, remainder);
                        } else {
                            spare.add(remainder);
                        }
                    }
                }
            }
        }
        input.setChanged();
        return spare;
    }

    public int ticks() {
        if (group.startsWith("b_armor_juggernaut")) {
            return 300;
        }
        if (group.startsWith("b_armor")) {
            return 160;
        }
        if (group.startsWith("c_melee")) {
            return 100;
        }
        if (group.startsWith("e_defense")) {
            return 200;
        }
        if (group.startsWith("e_aircraft")) {
            return 400;
        }
        if (group.startsWith("a_materials") || group.startsWith("d_explosives") || group.startsWith("f_ammo")) {
            return 60;
        }
        return 80;
    }

    public RecipeCategory category() {
        return RecipeCategory.of(group);
    }

    public static final class Serializer implements RecipeSerializer<WorkbenchRecipe> {
        @Override
        public MapCodec<WorkbenchRecipe> codec() {
            return CODEC;
        }

        @Override
        public StreamCodec<RegistryFriendlyByteBuf, WorkbenchRecipe> streamCodec() {
            return STREAM_CODEC;
        }
    }
}
