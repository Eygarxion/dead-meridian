package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;


public class VehicleStorage extends RandomizableContainerBlockEntity {
    private static final int SIZE = 27;
    private NonNullList<ItemStack> items = NonNullList.withSize(SIZE, ItemStack.EMPTY);
    private boolean placed;
    private boolean stocked;
    private int fuel = -1;

    public VehicleStorage(BlockPos pos, BlockState state) {
        super(ModBlockEntities.VEHICLE_STORAGE.get(), pos, state);
    }

    public void markPlaced() {
        placed = true;
        setChanged();
    }

    public int fuel() {
        if (fuel < 0 && level != null) {
            boolean dry = placed || BuiltInRegistries.BLOCK.getKey(getBlockState().getBlock()).getPath().contains("burnt");
            fuel = dry ? 0 : 1 + level.getRandom().nextInt(5);
            setChanged();
        }
        return Math.max(0, fuel);
    }

    public void drain(int amount) {
        fuel = Math.max(0, fuel() - amount);
        setChanged();
    }

    @Override
    public void unpackLootTable(Player player) {
        if (!placed && !stocked && getLootTable() == null && level != null && !level.isClientSide) {
            stocked = true;
            setLootTable(ContainerLoot.forBlock(getBlockState().getBlock()), level.getRandom().nextLong());
            setChanged();
        }
        super.unpackLootTable(player);
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable("container.deadmeridian.vehicle_storage");
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> items) {
        this.items = items;
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return ChestMenu.threeRows(id, inventory, this);
    }

    @Override
    public int getContainerSize() {
        return SIZE;
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        items = NonNullList.withSize(SIZE, ItemStack.EMPTY);
        placed = tag.getBoolean("Placed");
        stocked = tag.getBoolean("Stocked");
        fuel = tag.contains("Fuel") ? tag.getInt("Fuel") : -1;
        if (!tryLoadLootTable(tag)) {
            ContainerHelper.loadAllItems(tag, items, registries);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putBoolean("Placed", placed);
        tag.putBoolean("Stocked", stocked);
        if (fuel >= 0) {
            tag.putInt("Fuel", fuel);
        }
        if (!trySaveLootTable(tag)) {
            ContainerHelper.saveAllItems(tag, items, registries);
        }
    }
}
