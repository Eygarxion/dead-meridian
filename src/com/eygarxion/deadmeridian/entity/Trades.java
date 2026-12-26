package com.eygarxion.deadmeridian.entity;

import com.eygarxion.deadmeridian.fuel.Fuel;
import com.eygarxion.deadmeridian.registry.ModItems;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.ItemLike;

import java.util.Optional;
import java.util.function.Supplier;

public final class Trades {
    public static final String[] ROLES = {"civilian", "doctor", "technician", "farmer", "cook", "quartermaster", "assistant"};
    private static final int COINS_PER_NOTE = 10;
    private static final int HALF_CAN_PRICE = 25;

    private Trades() {
    }

    private record Deal(Supplier<? extends ItemLike> item, int count, int price, int stock, boolean buying) {
    }

    private static Deal sell(Supplier<? extends ItemLike> item, int count, int price, int stock) {
        return new Deal(item, count, price, stock, false);
    }

    private static Deal buy(Supplier<? extends ItemLike> item, int count, int price, int stock) {
        return new Deal(item, count, price, stock, true);
    }

    private static Supplier<ItemLike> can(String name) {
        return () -> ModItems.SEALED_CANS.stream().filter(h -> h.getId().getPath().equals("canned_" + name)).findFirst().map(h -> (ItemLike) h.get())
                .orElse(Items.BREAD);
    }

    private static Deal[] deals(int role) {
        return switch (role) {
            case 1 -> new Deal[]{sell(ModItems.BANDAGE, 1, 5, 4), sell(ModItems.PAINKILLERS, 1, 8, 3), sell(ModItems.FIRST_AID_KIT, 1, 20, 1),
                    sell(ModItems.ANTIDOTE, 1, 30, 1), buy(() -> Items.SPIDER_EYE, 2, 2, 4)};
            case 2 -> new Deal[]{sell(() -> Items.REDSTONE, 6, 4, 4), sell(() -> Items.COPPER_INGOT, 3, 6, 3),
                    sell(ModItems.NIGHT_VISION_GOGGLES, 1, 60, 1), sell(ModItems.MOTION_SENSOR, 1, 45, 1),
                    sell(ModItems.EMPTY_GASOLINE_CAN, 1, 6, 2), buy(() -> Items.IRON_INGOT, 2, 4, 6), buy(() -> Items.GOLD_INGOT, 1, 6, 3)};
            case 3 -> new Deal[]{sell(() -> Items.POTATO, 4, 2, 6), sell(() -> Items.CARROT, 4, 2, 6), sell(() -> Items.WHEAT_SEEDS, 8, 1, 4),
                    sell(() -> Items.BREAD, 2, 3, 4), buy(() -> Items.WHEAT, 10, 3, 6), buy(() -> Items.BONE_MEAL, 6, 2, 4)};
            case 4 -> new Deal[]{sell(() -> Items.BREAD, 1, 3, 6), sell(can("stew"), 1, 5, 4), sell(ModItems.CHIPS, 1, 4, 4),
                    sell(ModItems.CHOCOLATE_BAR, 1, 4, 4), sell(ModItems.CAN_OPENER, 1, 10, 1), buy(() -> Items.POTATO, 6, 2, 6),
                    buy(() -> Items.BEEF, 2, 3, 4)};
            case 5 -> new Deal[]{sell(ModItems.ENERGY_DRINK, 1, 3, 4), sell(ModItems.GRANOLA_BAR, 2, 5, 4), sell(ModItems.KEVLAR_FABRIC, 1, 20, 2),
                    sell(ModItems.BITE_GUARD, 1, 25, 1), sell(ModItems.MILITARY_RADIO, 1, 50, 1), sell(() -> Items.TORCH, 8, 2, 6),
                    buy(() -> Items.GUNPOWDER, 4, 3, 6), buy(() -> Items.IRON_INGOT, 2, 4, 6)};
            case 6 -> new Deal[]{sell(ModItems.IODINE_PILLS, 1, 6, 3), sell(ModItems.GEIGER_COUNTER, 1, 40, 1), sell(() -> Items.PAPER, 6, 1, 4),
                    buy(() -> Items.GLASS_BOTTLE, 4, 2, 4)};
            default -> new Deal[]{sell(ModItems.BANDAGE, 1, 4, 2), sell(can("beans"), 1, 6, 2), sell(ModItems.CRACKERS, 2, 4, 3),
                    buy(can("corn"), 2, 5, 2)};
        };
    }

    private static ItemCost price(int coins) {
        return coins >= COINS_PER_NOTE && coins % COINS_PER_NOTE == 0 ? new ItemCost(ModItems.BANKNOTE.get(), coins / COINS_PER_NOTE)
                : new ItemCost(ModItems.COIN.get(), coins);
    }

    public static MerchantOffers offers(int role, int tier, RandomSource random) {
        float factor = tier >= 3 ? 0.8F : tier == 0 ? 1.25F : 1.0F;
        MerchantOffers offers = new MerchantOffers();
        for (Deal deal : deals(role)) {
            Item item = deal.item().get().asItem();
            if (deal.buying()) {
                int pay = Math.max(1, Math.round(deal.price() / factor));
                offers.add(new MerchantOffer(new ItemCost(item, deal.count()), Optional.empty(), new ItemStack(ModItems.COIN.get(), pay),
                        deal.stock(), 0, 0.0F));
            } else {
                int cost = Math.max(1, (int) Math.ceil(deal.price() * factor));
                ItemCost first = cost > 64 ? new ItemCost(ModItems.BANKNOTE.get(), (cost + COINS_PER_NOTE - 1) / COINS_PER_NOTE) : price(cost);
                offers.add(new MerchantOffer(first, Optional.empty(), new ItemStack(item, deal.count()), deal.stock(), 0, 0.0F));
            }
        }
        if (role == 2) {
            offers.add(new MerchantOffer(price(Math.max(1, (int) Math.ceil(HALF_CAN_PRICE * factor))), Optional.empty(), Fuel.can(Fuel.FULL / 2), 1,
                    0, 0.0F));
        }
        if (role == 0 || role == 5) {
            offers.add(new MerchantOffer(new ItemCost(ModItems.COIN.get(), COINS_PER_NOTE), Optional.empty(),
                    new ItemStack(ModItems.BANKNOTE.get()), 16, 0, 0.0F));
            offers.add(new MerchantOffer(new ItemCost(ModItems.BANKNOTE.get(), 1), Optional.empty(),
                    new ItemStack(ModItems.COIN.get(), COINS_PER_NOTE), 16, 0, 0.0F));
        }
        return offers;
    }
}
