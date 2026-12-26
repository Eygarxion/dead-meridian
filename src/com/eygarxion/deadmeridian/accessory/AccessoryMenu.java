package com.eygarxion.deadmeridian.accessory;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModMenus;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.SlotItemHandler;

import java.util.List;

public class AccessoryMenu extends AbstractContainerMenu {
    public static final int PANEL_X = -21;
    private static final List<ResourceLocation> ACCESSORY_ICONS = List.of(DeadMeridian.id("item/empty_slot_eyes"),
            DeadMeridian.id("item/empty_slot_device"), DeadMeridian.id("item/empty_slot_back"), DeadMeridian.id("item/empty_slot_arm"));
    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
    private static final ResourceLocation[] ARMOR_ICONS = {InventoryMenu.EMPTY_ARMOR_SLOT_HELMET, InventoryMenu.EMPTY_ARMOR_SLOT_CHESTPLATE,
            InventoryMenu.EMPTY_ARMOR_SLOT_LEGGINGS, InventoryMenu.EMPTY_ARMOR_SLOT_BOOTS};
    private static final int ARMOR_START = AccessorySlots.SIZE;
    private static final int INVENTORY_START = ARMOR_START + 5;
    private static final int HOTBAR_START = INVENTORY_START + 27;
    private static final int END = HOTBAR_START + 9;

    public AccessoryMenu(int id, Inventory inventory) {
        this(id, inventory, new AccessorySlots());
    }

    public AccessoryMenu(int id, Inventory inventory, AccessorySlots accessories) {
        super(ModMenus.ACCESSORIES.get(), id);
        Player player = inventory.player;
        for (int i = 0; i < AccessorySlots.SIZE; i++) {
            addSlot(new SlotItemHandler(accessories, i, PANEL_X + 4, 8 + i * 18)).setBackground(InventoryMenu.BLOCK_ATLAS, ACCESSORY_ICONS.get(i));
        }
        for (int i = 0; i < 4; i++) {
            EquipmentSlot type = ARMOR[i];
            addSlot(new Slot(inventory, 39 - i, 8, 8 + i * 18) {
                @Override
                public boolean mayPlace(ItemStack stack) {
                    return player.getEquipmentSlotForItem(stack) == type;
                }

                @Override
                public int getMaxStackSize() {
                    return 1;
                }
            }).setBackground(InventoryMenu.BLOCK_ATLAS, ARMOR_ICONS[i]);
        }
        addSlot(new Slot(inventory, 40, 77, 62)).setBackground(InventoryMenu.BLOCK_ATLAS, InventoryMenu.EMPTY_ARMOR_SLOT_SHIELD);
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 8 + col * 18, 142));
        }
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        if (index < INVENTORY_START) {
            if (!moveItemStackTo(stack, INVENTORY_START, END, true)) {
                return ItemStack.EMPTY;
            }
        } else if (!moveItemStackTo(stack, 0, ARMOR_START, false) && !moveToArmor(player, stack)) {
            boolean moved = index < HOTBAR_START ? moveItemStackTo(stack, HOTBAR_START, END, false)
                    : moveItemStackTo(stack, INVENTORY_START, HOTBAR_START, false);
            if (!moved) {
                return ItemStack.EMPTY;
            }
        }
        if (stack.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return copy;
    }

    private boolean moveToArmor(Player player, ItemStack stack) {
        EquipmentSlot type = player.getEquipmentSlotForItem(stack);
        for (int i = 0; i < 4; i++) {
            if (ARMOR[i] == type) {
                return moveItemStackTo(stack, ARMOR_START + i, ARMOR_START + i + 1, false);
            }
        }
        return false;
    }

    @Override
    public boolean stillValid(Player player) {
        return player.isAlive();
    }
}
