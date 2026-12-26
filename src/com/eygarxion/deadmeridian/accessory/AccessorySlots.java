package com.eygarxion.deadmeridian.accessory;

import com.eygarxion.deadmeridian.network.AccessorySync;
import com.eygarxion.deadmeridian.registry.ModTags;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.attachment.IAttachmentHolder;
import net.neoforged.neoforge.items.ItemStackHandler;

import java.util.ArrayList;
import java.util.List;

public class AccessorySlots extends ItemStackHandler {
    public static final List<TagKey<Item>> SLOTS = List.of(ModTags.ACCESSORY_EYES, ModTags.ACCESSORY_DEVICE, ModTags.ACCESSORY_BACK,
            ModTags.ACCESSORY_ARM);
    public static final int BACK = 2;
    public static final int ARM = 3;
    public static final int SIZE = SLOTS.size();
    private final IAttachmentHolder owner;

    public AccessorySlots() {
        this(null);
    }

    public AccessorySlots(IAttachmentHolder owner) {
        super(SIZE);
        this.owner = owner;
    }

    @Override
    public boolean isItemValid(int slot, ItemStack stack) {
        return stack.is(SLOTS.get(slot));
    }

    @Override
    public int getSlotLimit(int slot) {
        return 1;
    }

    @Override
    public void deserializeNBT(HolderLookup.Provider registries, CompoundTag tag) {
        super.deserializeNBT(registries, tag);
        if (stacks.size() == SIZE) {
            return;
        }
        List<ItemStack> loaded = new ArrayList<>(stacks);
        setSize(SIZE);
        for (ItemStack stack : loaded) {
            for (int i = 0; i < SIZE; i++) {
                if (!stack.isEmpty() && stacks.get(i).isEmpty() && isItemValid(i, stack)) {
                    stacks.set(i, stack);
                    break;
                }
            }
        }
    }

    @Override
    protected void onContentsChanged(int slot) {
        if (owner instanceof ServerPlayer player) {
            AccessorySync.broadcast(player);
        }
    }

    public ItemStack find(Item item) {
        for (int i = 0; i < getSlots(); i++) {
            if (getStackInSlot(i).is(item)) {
                return getStackInSlot(i);
            }
        }
        return ItemStack.EMPTY;
    }

    public boolean has(Item item) {
        return !find(item).isEmpty();
    }
}
