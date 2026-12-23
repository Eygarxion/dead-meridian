package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.world.Belongings;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.Containers;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;


final class VehicleBag extends SimpleContainer implements Belongings {
    private final Entity owner;
    private final String title;

    VehicleBag(Entity owner, int rows, String title) {
        super(rows * 9);
        this.owner = owner;
        this.title = title;
    }

    @Override
    public boolean stillValid(Player player) {
        return !owner.isRemoved() && player.distanceToSqr(owner) < 64.0;
    }

    void open(Player player) {
        if (owner.level().isClientSide) {
            return;
        }
        int rows = getContainerSize() / 9;
        player.openMenu(new SimpleMenuProvider((id, inventory, opener) -> new ChestMenu(rows == 1 ? MenuType.GENERIC_9x1 : MenuType.GENERIC_9x2,
                id, inventory, this, rows), Component.translatable(title)));
        owner.playSound(SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.8F, 0.9F);
    }

    void spill() {
        Containers.dropContents(owner.level(), owner, this);
    }

    void save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag items = new ListTag();
        for (int slot = 0; slot < getContainerSize(); slot++) {
            ItemStack stack = getItem(slot);
            if (!stack.isEmpty()) {
                CompoundTag entry = new CompoundTag();
                entry.putByte("Slot", (byte) slot);
                items.add(stack.save(registries, entry));
            }
        }
        tag.put("Items", items);
    }

    void load(CompoundTag tag, HolderLookup.Provider registries) {
        clearContent();
        for (Tag entry : tag.getList("Items", Tag.TAG_COMPOUND)) {
            int slot = ((CompoundTag) entry).getByte("Slot") & 255;
            if (slot < getContainerSize()) {
                ItemStack.parse(registries, entry).ifPresent(stack -> setItem(slot, stack));
            }
        }
    }
}
