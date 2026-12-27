package com.eygarxion.deadmeridian.crafting;

import com.eygarxion.deadmeridian.registry.ModAttributes;
import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import com.eygarxion.deadmeridian.registry.ModRecipes;
import com.eygarxion.deadmeridian.skill.SkillEffects;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.Containers;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.List;

public class WorkbenchBlockEntity extends BlockEntity {
    public static final int INPUTS = 6;
    private final SimpleContainer input = new SimpleContainer(INPUTS) {
        @Override
        public void setChanged() {
            super.setChanged();
            WorkbenchBlockEntity.this.setChanged();
        }
    };
    private final SimpleContainer output = new SimpleContainer(1) {
        @Override
        public void setChanged() {
            super.setChanged();
            WorkbenchBlockEntity.this.setChanged();
        }

        @Override
        public boolean canPlaceItem(int slot, ItemStack stack) {
            return false;
        }
    };
    private final List<ItemStack> held = new ArrayList<>();
    private ResourceLocation job;
    private int progress;
    private int total;
    private int left;
    private final ContainerData data = new ContainerData() {
        @Override
        public int get(int index) {
            return switch (index) {
                case 0 -> progress;
                case 1 -> total;
                case 2 -> jobIndex();
                default -> left;
            };
        }

        @Override
        public void set(int index, int value) {
        }

        @Override
        public int getCount() {
            return 4;
        }
    };

    public WorkbenchBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.WORKBENCH.get(), pos, state);
    }

    public SimpleContainer input() {
        return input;
    }

    public SimpleContainer output() {
        return output;
    }

    public ContainerData data() {
        return data;
    }

    private List<RecipeHolder<WorkbenchRecipe>> recipes() {
        return ModRecipes.workbench(level.getRecipeManager());
    }

    private int jobIndex() {
        if (job == null || level == null) {
            return -1;
        }
        List<RecipeHolder<WorkbenchRecipe>> recipes = recipes();
        for (int i = 0; i < recipes.size(); i++) {
            if (recipes.get(i).id().equals(job)) {
                return i;
            }
        }
        return -1;
    }

    private RecipeHolder<WorkbenchRecipe> current() {
        if (job == null) {
            return null;
        }
        for (RecipeHolder<WorkbenchRecipe> holder : recipes()) {
            if (holder.id().equals(job)) {
                return holder;
            }
        }
        return null;
    }

    public boolean fits(ItemStack result) {
        ItemStack out = output.getItem(0);
        return out.isEmpty() || ItemStack.isSameItemSameComponents(out, result) && out.getCount() + result.getCount() <= out.getMaxStackSize();
    }

    public void start(Player player, int index, int times) {
        List<RecipeHolder<WorkbenchRecipe>> recipes = recipes();
        if (index < 0 || index >= recipes.size()) {
            return;
        }
        RecipeHolder<WorkbenchRecipe> holder = recipes.get(index);
        WorkbenchRecipe recipe = holder.value();
        if (job != null) {
            if (!job.equals(holder.id())) {
                player.displayClientMessage(Component.translatable("gui.deadmeridian.workbench.busy"), true);
            }
            return;
        }
        if (!recipe.ready(input, player.getInventory())) {
            player.displayClientMessage(Component.translatable("gui.deadmeridian.workbench.missing"), true);
            return;
        }
        if (!fits(recipe.result())) {
            player.displayClientMessage(Component.translatable("gui.deadmeridian.workbench.full"), true);
            return;
        }
        if (recipe.oversized()) {
            held.addAll(recipe.gather(input, player.getInventory()));
        }
        job = holder.id();
        left = recipe.oversized() ? 1 : times;
        progress = 0;
        total = Math.max(20, (int) Math.round(recipe.ticks() * (1.0 - SkillEffects.value(player, ModAttributes.CRAFT_SPEED))));
        setChanged();
        level.playSound(null, worldPosition, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 0.4F, 0.8F);
    }

    public void cancel() {
        if (job != null) {
            job = null;
            progress = 0;
            total = 0;
            release();
            setChanged();
        }
    }

    private void release() {
        for (ItemStack stack : held) {
            Containers.dropItemStack(level, worldPosition.getX() + 0.5, worldPosition.getY() + 1.0, worldPosition.getZ() + 0.5, stack);
        }
        held.clear();
    }

    private List<ItemStack> spend() {
        List<ItemStack> spare = new ArrayList<>();
        for (ItemStack stack : held) {
            ItemStack remainder = stack.getCraftingRemainingItem();
            if (!remainder.isEmpty()) {
                remainder.setCount(stack.getCount());
                spare.add(remainder);
            }
        }
        held.clear();
        return spare;
    }

    public static void tick(Level level, BlockPos pos, BlockState state, WorkbenchBlockEntity bench) {
        if (bench.job == null) {
            return;
        }
        RecipeHolder<WorkbenchRecipe> holder = bench.current();
        if (holder == null || bench.held.isEmpty() && !holder.value().matches(bench.input) || !bench.fits(holder.value().result())) {
            bench.cancel();
            return;
        }
        bench.progress++;
        if (bench.progress % 20 == 0) {
            level.playSound(null, pos, SoundEvents.ANVIL_STEP, SoundSource.BLOCKS, 0.25F, 1.2F + level.random.nextFloat() * 0.3F);
        }
        if (bench.progress < bench.total) {
            bench.setChanged();
            return;
        }
        WorkbenchRecipe recipe = holder.value();
        List<ItemStack> spare = bench.held.isEmpty() ? recipe.consume(bench.input) : bench.spend();
        ItemStack out = bench.output.getItem(0);
        if (out.isEmpty()) {
            bench.output.setItem(0, recipe.result().copy());
        } else {
            out.grow(recipe.result().getCount());
            bench.output.setChanged();
        }
        for (ItemStack stack : spare) {
            Containers.dropItemStack(level, pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, stack);
        }
        bench.left--;
        bench.progress = 0;
        if (bench.left <= 0 || !recipe.matches(bench.input) || !bench.fits(recipe.result())) {
            bench.job = null;
            bench.total = 0;
        }
        bench.setChanged();
        level.playSound(null, pos, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 0.7F, 1.0F);
    }

    public void dropAll() {
        Containers.dropContents(level, worldPosition, input);
        Containers.dropContents(level, worldPosition, output);
        release();
        job = null;
    }

    private ItemStack crate() {
        if (held.isEmpty()) {
            return ItemStack.EMPTY;
        }
        ItemStack crate = new ItemStack(Items.BARREL);
        crate.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(held));
        return crate;
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        NonNullList<ItemStack> items = NonNullList.withSize(INPUTS + 1, ItemStack.EMPTY);
        for (int i = 0; i < INPUTS; i++) {
            items.set(i, input.getItem(i));
        }
        items.set(INPUTS, output.isEmpty() ? crate() : output.getItem(0));
        ContainerHelper.saveAllItems(tag, items, registries);
        if (job != null) {
            tag.putString("Job", job.toString());
            tag.putInt("Progress", progress);
            tag.putInt("Total", total);
            tag.putInt("Left", left);
        }
        if (!held.isEmpty()) {
            ListTag saved = new ListTag();
            for (ItemStack stack : held) {
                saved.add(stack.save(registries));
            }
            tag.put("Held", saved);
        }
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        NonNullList<ItemStack> items = NonNullList.withSize(INPUTS + 1, ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, items, registries);
        for (int i = 0; i < INPUTS; i++) {
            input.setItem(i, items.get(i));
        }
        job = tag.contains("Job") ? ResourceLocation.tryParse(tag.getString("Job")) : null;
        progress = tag.getInt("Progress");
        total = tag.getInt("Total");
        left = tag.getInt("Left");
        held.clear();
        for (Tag stack : tag.getList("Held", Tag.TAG_COMPOUND)) {
            ItemStack.parse(registries, stack).ifPresent(held::add);
        }
        output.setItem(0, !held.isEmpty() && items.get(INPUTS).is(Items.BARREL) ? ItemStack.EMPTY : items.get(INPUTS));
    }
}
