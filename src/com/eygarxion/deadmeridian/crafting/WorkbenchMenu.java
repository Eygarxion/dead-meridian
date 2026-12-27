package com.eygarxion.deadmeridian.crafting;

import com.eygarxion.deadmeridian.registry.ModMenus;
import com.eygarxion.deadmeridian.registry.ModRecipes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;

import java.util.List;

public class WorkbenchMenu extends AbstractContainerMenu {
    public static final int CANCEL = 100000;
    public static final int ATTACH = 100001;
    public static final int BATCH = 1000000;
    public static final int INPUT_X = 242;
    public static final int INPUT_Y = 22;
    public static final int OUTPUT_X = 308;
    public static final int OUTPUT_Y = 31;
    public static final int INVENTORY_X = 88;
    public static final int INVENTORY_Y = 156;
    private final Container input;
    private final Container output;
    private final ContainerData data;
    private final WorkbenchBlockEntity bench;
    private final Player player;

    public WorkbenchMenu(int id, Inventory inventory) {
        this(id, inventory, null, new SimpleContainer(WorkbenchBlockEntity.INPUTS), new SimpleContainer(1), new SimpleContainerData(4));
    }

    public WorkbenchMenu(int id, Inventory inventory, WorkbenchBlockEntity bench) {
        this(id, inventory, bench, bench.input(), bench.output(), bench.data());
    }

    private WorkbenchMenu(int id, Inventory inventory, WorkbenchBlockEntity bench, Container input, Container output, ContainerData data) {
        super(ModMenus.WORKBENCH.get(), id);
        this.bench = bench;
        this.input = input;
        this.output = output;
        this.data = data;
        this.player = inventory.player;
        for (int row = 0; row < 2; row++) {
            for (int col = 0; col < 3; col++) {
                addSlot(new Slot(input, col + row * 3, INPUT_X + col * 18, INPUT_Y + row * 18));
            }
        }
        addSlot(new Slot(output, 0, OUTPUT_X, OUTPUT_Y) {
            @Override
            public boolean mayPlace(ItemStack stack) {
                return false;
            }
        });
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, INVENTORY_X + col * 18, INVENTORY_Y + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, INVENTORY_X + col * 18, INVENTORY_Y + 58));
        }
        addDataSlots(data);
    }

    public List<RecipeHolder<WorkbenchRecipe>> recipes() {
        return ModRecipes.workbench(player.level().getRecipeManager());
    }

    public Container input() {
        return input;
    }

    public Container output() {
        return output;
    }

    public int progress() {
        return data.get(0);
    }

    public int total() {
        return data.get(1);
    }

    public int job() {
        return data.get(2);
    }

    public int left() {
        return data.get(3);
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (bench == null) {
            return false;
        }
        if (id == CANCEL) {
            bench.cancel();
            return true;
        }
        if (id == ATTACH) {
            return player instanceof ServerPlayer server && WorkbenchExtension.open(server, bench.getBlockPos());
        }
        bench.start(player, id % BATCH, Math.min(1 + id / BATCH, 64));
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        int station = WorkbenchBlockEntity.INPUTS + 1;
        if (index < station) {
            if (!moveItemStackTo(stack, station, slots.size(), true)) {
                return ItemStack.EMPTY;
            }
        } else if (!moveItemStackTo(stack, 0, WorkbenchBlockEntity.INPUTS, false)) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            slot.set(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        slot.onTake(player, stack);
        return copy;
    }

    @Override
    public boolean stillValid(Player player) {
        return bench == null || !bench.isRemoved() && player.distanceToSqr(bench.getBlockPos().getCenter()) < 64.0;
    }
}
