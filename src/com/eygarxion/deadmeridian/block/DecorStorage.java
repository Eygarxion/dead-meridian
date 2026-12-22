package com.eygarxion.deadmeridian.block;

import com.eygarxion.deadmeridian.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;


public class DecorStorage extends RandomizableContainerBlockEntity {
    private final int rows;
    private NonNullList<ItemStack> items;
    private boolean placed;
    private boolean stocked;

    public DecorStorage(BlockPos pos, BlockState state) {
        super(ModBlockEntities.DECOR_STORAGE.get(), pos, state);
        rows = state.getBlock() instanceof StorageHolder holder ? holder.rows() : 1;
        items = NonNullList.withSize(rows * 9, ItemStack.EMPTY);
    }

    public void markPlaced() {
        placed = true;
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
        return getBlockState().getBlock().getName();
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
        MenuType<ChestMenu> type = switch (rows) {
            case 1 -> MenuType.GENERIC_9x1;
            case 2 -> MenuType.GENERIC_9x2;
            case 3 -> MenuType.GENERIC_9x3;
            case 4 -> MenuType.GENERIC_9x4;
            case 5 -> MenuType.GENERIC_9x5;
            default -> MenuType.GENERIC_9x6;
        };
        return new ChestMenu(type, id, inventory, this, Math.min(rows, 6));
    }

    @Override
    public int getContainerSize() {
        return rows * 9;
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        items = NonNullList.withSize(rows * 9, ItemStack.EMPTY);
        placed = tag.getBoolean("Placed");
        stocked = tag.getBoolean("Stocked");
        if (!tryLoadLootTable(tag)) {
            ContainerHelper.loadAllItems(tag, items, registries);
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putBoolean("Placed", placed);
        tag.putBoolean("Stocked", stocked);
        if (!trySaveLootTable(tag)) {
            ContainerHelper.saveAllItems(tag, items, registries);
        }
    }
}
