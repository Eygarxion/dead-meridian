package com.eygarxion.deadmeridian.world;

import com.eygarxion.deadmeridian.compat.BanditGuns;
import com.eygarxion.deadmeridian.network.KitPrompt;
import com.eygarxion.deadmeridian.registry.ModAttachments;
import com.eygarxion.deadmeridian.registry.ModItems;
import com.eygarxion.deadmeridian.registry.ModWeapons;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.network.PacketDistributor;
import java.util.ArrayList;
import java.util.List;


public final class StarterKits {
    public static final String[] NAMES = {"police", "survivor", "builder", "hunter", "medic", "technician"};

    private StarterKits() {
    }

    public static List<ItemStack> contents(Level level, int kit) {
        List<ItemStack> items = new ArrayList<>();
        switch (kit) {
            case 0 -> {
                if (ModList.get().isLoaded("tacz") && GameProfile.on(GameProfile.TACZ_NPC_GUNS)) {
                    items.add(BanditGuns.starter(level, "glock_17"));
                    items.add(BanditGuns.ammo("9mm", 42));
                } else {
                    items.add(new ItemStack(ModWeapons.POLICE_BATON.get()));
                }
                items.add(new ItemStack(Items.BREAD, 4));
            }
            case 1 -> {
                items.add(new ItemStack(ModWeapons.BASEBALL_BAT.get()));
                items.add(new ItemStack(Items.APPLE, 8));
                items.add(new ItemStack(ModItems.BANDAGE.get(), 3));
            }
            case 2 -> {
                items.add(new ItemStack(ModWeapons.HAMMER.get()));
                items.add(new ItemStack(Items.STONE_PICKAXE));
                items.add(new ItemStack(Items.STONE_SHOVEL));
                items.add(new ItemStack(Items.BREAD, 4));
            }
            case 3 -> {
                items.add(new ItemStack(Items.BOW));
                items.add(new ItemStack(Items.ARROW, 24));
                items.add(new ItemStack(ModWeapons.HUNTING_KNIFE.get()));
                items.add(new ItemStack(Items.COOKED_BEEF, 3));
            }
            case 4 -> {
                items.add(new ItemStack(ModWeapons.METAL_PIPE.get()));
                items.add(new ItemStack(ModItems.FIRST_AID_KIT.get()));
                items.add(new ItemStack(ModItems.BANDAGE.get(), 4));
                items.add(new ItemStack(ModItems.PAINKILLERS.get(), 2));
                items.add(new ItemStack(Items.BREAD, 2));
            }
            case 5 -> {
                items.add(new ItemStack(ModItems.GEIGER_COUNTER.get()));
                items.add(new ItemStack(ModItems.IODINE_PILLS.get(), 4));
                items.add(new ItemStack(ModWeapons.CROWBAR.get()));
                items.add(new ItemStack(Items.BREAD, 3));
            }
            default -> {
            }
        }
        return items;
    }

    public static boolean pending(ServerPlayer player) {
        return player.getData(ModAttachments.KIT) == 0 && player.getData(ModAttachments.GENDER) >= 0;
    }

    public static void ask(ServerPlayer player) {
        if (pending(player)) {
            PacketDistributor.sendToPlayer(player, new KitPrompt((byte) 0));
        }
    }

    public static void choose(ServerPlayer player, int kit) {
        if (!pending(player) || kit < 0 || kit >= NAMES.length) {
            return;
        }
        player.setData(ModAttachments.KIT, kit + 1);
        for (ItemStack stack : contents(player.level(), kit)) {
            if (!player.getInventory().add(stack)) {
                player.drop(stack, false);
            }
        }
        player.inventoryMenu.broadcastChanges();
    }
}
