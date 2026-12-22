package com.eygarxion.deadmeridian.attach;

import com.eygarxion.deadmeridian.block.WorkbenchBlock;
import com.eygarxion.deadmeridian.registry.ModBlocks;
import net.minecraft.core.component.DataComponents;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;


public class AttachMenu extends AbstractContainerMenu {
    public static final int TARGET = 0;
    public static final int EFFECT = 1;
    public static final int UPGRADE = 2;
    public static final int CONFIRM = 0;
    public static final int CRAFTING = 1;
    public static final int TARGET_X = 26;
    public static final int TARGET_Y = 44;
    public static final int EFFECT_X = 98;
    public static final int EFFECT_Y = 28;
    public static final int UPGRADE_X = 98;
    public static final int UPGRADE_Y = 60;
    public static final int INVENTORY_X = 8;
    public static final int INVENTORY_Y = 116;

    private final Container gear = new SimpleContainer(3) {
        @Override
        public void setChanged() {
            super.setChanged();
            slotsChanged(this);
        }
    };
    private final ContainerLevelAccess access;

    public AttachMenu(int id, Inventory inventory) {
        this(id, inventory, ContainerLevelAccess.NULL);
    }

    public AttachMenu(int id, Inventory inventory, ContainerLevelAccess access) {
        super(AttachRegistry.ATTACH_MENU.get(), id);
        this.access = access;
        addSlot(new Slot(gear, TARGET, TARGET_X, TARGET_Y) {
            @Override
            public boolean mayPlace(ItemStack stack) {
                return Attachments.attachable(stack);
            }

            @Override
            public int getMaxStackSize() {
                return 1;
            }
        });
        addSlot(new Slot(gear, EFFECT, EFFECT_X, EFFECT_Y) {
            @Override
            public boolean mayPlace(ItemStack stack) {
                return stack.getItem() instanceof AttachmentItem item && item.attachment().effect();
            }

            @Override
            public int getMaxStackSize() {
                return 1;
            }
        });
        addSlot(new Slot(gear, UPGRADE, UPGRADE_X, UPGRADE_Y) {
            @Override
            public boolean mayPlace(ItemStack stack) {
                return stack.getItem() instanceof AttachmentItem item && !item.attachment().effect();
            }

            @Override
            public int getMaxStackSize() {
                return 1;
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
    }

    public ItemStack target() {
        return gear.getItem(TARGET);
    }

    public ItemStack pending(boolean effect) {
        return gear.getItem(effect ? EFFECT : UPGRADE);
    }

    public enum Problem {
        NONE, NO_TARGET, NOTHING, WRONG_GEAR, FILLED
    }

    public Problem check() {
        ItemStack target = target();
        if (target.isEmpty()) {
            return Problem.NO_TARGET;
        }
        ItemStack effect = pending(true);
        ItemStack upgrade = pending(false);
        if (effect.isEmpty() && upgrade.isEmpty()) {
            return Problem.NOTHING;
        }
        Attachments data = Attachments.of(target);
        boolean weapon = Attachments.weapon(target);
        for (ItemStack stack : new ItemStack[]{effect, upgrade}) {
            if (stack.getItem() instanceof AttachmentItem item) {
                if (item.attachment().weapon() != weapon) {
                    return Problem.WRONG_GEAR;
                }
                if (data.filled(item.attachment().effect())) {
                    return Problem.FILLED;
                }
            }
        }
        return Problem.NONE;
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (id == CRAFTING) {
            access.execute((level, pos) -> {
                clearContainer(player, gear);
                WorkbenchBlock.open(player, level, pos);
            });
            return true;
        }
        if (id != CONFIRM || check() != Problem.NONE) {
            return false;
        }
        ItemStack target = target();
        Attachments data = Attachments.of(target);
        for (boolean effect : new boolean[]{true, false}) {
            ItemStack stack = pending(effect);
            if (stack.getItem() instanceof AttachmentItem item) {
                data = data.with(item.attachment());
                if (item.attachment() == Attachment.REINFORCED_SHAFT || item.attachment() == Attachment.REINFORCED_LINING) {
                    Integer max = target.get(DataComponents.MAX_DAMAGE);
                    if (max != null) {
                        target.set(DataComponents.MAX_DAMAGE, (int) Math.round(max * 1.6));
                    }
                }
                stack.shrink(1);
            }
        }
        target.set(AttachRegistry.ATTACHMENTS.get(), data);
        gear.setChanged();
        access.execute((level, pos) -> level.playSound(null, pos, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 1.0F, 0.9F));
        broadcastChanges();
        return true;
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        access.execute((level, pos) -> clearContainer(player, gear));
    }

    @Override
    public boolean stillValid(Player player) {
        return stillValid(access, player, ModBlocks.MILITARY_WORKBENCH.get());
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = getSlot(index);
        if (slot == null || !slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        if (index < 3) {
            if (!moveItemStackTo(stack, 3, 39, true)) {
                return ItemStack.EMPTY;
            }
        } else {
            boolean moved = false;
            for (int i = 0; i < 3 && !moved; i++) {
                Slot target = getSlot(i);
                if (!target.hasItem() && target.mayPlace(stack)) {
                    target.set(stack.split(1));
                    moved = true;
                }
            }
            if (!moved) {
                return ItemStack.EMPTY;
            }
        }
        if (stack.isEmpty()) {
            slot.set(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        return copy;
    }
}
