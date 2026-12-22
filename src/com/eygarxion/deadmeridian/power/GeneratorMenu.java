package com.eygarxion.deadmeridian.power;

import com.eygarxion.deadmeridian.registry.ModMenus;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;


public class GeneratorMenu extends AbstractContainerMenu {
    public static final int FUEL_X = 44;
    public static final int FUEL_Y = 36;
    private final ContainerData data;
    private final GeneratorBlockEntity generator;

    public GeneratorMenu(int id, Inventory inventory) {
        this(id, inventory, null, new SimpleContainer(1), new SimpleContainerData(3));
    }

    public GeneratorMenu(int id, Inventory inventory, GeneratorBlockEntity generator, ContainerData data) {
        this(id, inventory, generator, generator.fuel(), data);
    }

    private GeneratorMenu(int id, Inventory inventory, GeneratorBlockEntity generator, Container fuel, ContainerData data) {
        super(ModMenus.GENERATOR.get(), id);
        this.generator = generator;
        this.data = data;
        addSlot(new Slot(fuel, 0, FUEL_X, FUEL_Y) {
            @Override
            public boolean mayPlace(ItemStack stack) {
                return GeneratorBlockEntity.burnTime(stack) > 0;
            }
        });
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 8 + col * 18, 142));
        }
        addDataSlots(data);
    }

    public int burn() {
        return data.get(0);
    }

    public int burnMax() {
        return data.get(1);
    }

    public boolean enabled() {
        return (data.get(2) & 1) != 0;
    }

    public boolean running() {
        return (data.get(2) & 2) != 0;
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (id == 0 && generator != null) {
            generator.toggle(player);
            return true;
        }
        return false;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        if (index == 0) {
            if (!moveItemStackTo(stack, 1, 37, true)) {
                return ItemStack.EMPTY;
            }
        } else if (GeneratorBlockEntity.burnTime(stack) > 0) {
            if (!moveItemStackTo(stack, 0, 1, false)) {
                return ItemStack.EMPTY;
            }
        } else {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.set(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return copy;
    }

    @Override
    public boolean stillValid(Player player) {
        return generator == null || (!generator.isRemoved() && player.distanceToSqr(generator.getBlockPos().getCenter()) < 64.0);
    }
}
