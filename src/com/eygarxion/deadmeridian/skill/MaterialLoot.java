package com.eygarxion.deadmeridian.skill;

import com.eygarxion.deadmeridian.DeadMeridian;
import com.eygarxion.deadmeridian.registry.ModItems;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.storage.loot.LootContext;

import java.util.List;

public final class MaterialLoot {
    private static final List<String> SKIPPED = List.of("classified", "boss_arena", "nuclear_rare", "research_rare", "hospital_rare");
    private static final List<String> FOOD_ONLY = List.of("fridge", "stove", "kitchen", "vending", "mailbox");
    private static final List<String> ARMED = List.of("military", "police", "prison", "armory", "ammo_crate", "gas_station", "radio",
            "safe_zone_supply");
    private static final List<String> WORKSHOP = List.of("scrapyard", "work_truck", "storage_barrel", "trunk", "gas_station", "waste", "military",
            "car", "nuclear_storage");
    private static final List<String> VALUABLES = List.of("city_store", "house", "filing_cabinet", "luggage", "wardrobe", "safe_zone_house",
            "classified", "city");

    private MaterialLoot() {
    }

    public static ObjectArrayList<ItemStack> add(ObjectArrayList<ItemStack> loot, LootContext context) {
        ResourceLocation id = context.getQueriedLootTableId();
        String path = id.getPath();
        if (!id.getNamespace().equals(DeadMeridian.MOD_ID) || !path.startsWith("chests/") && !path.startsWith("containers/")
                || any(SKIPPED, path) || any(FOOD_ONLY, path)) {
            return loot;
        }
        RandomSource random = context.getRandom();
        if (path.equals("containers/helicopter_wreck")) {
            loot.add(new ItemStack(ModItems.SCRAP_ROTOR.get()));
        }
        boolean chest = path.startsWith("chests/");
        float scale = chest ? 1.0F : 0.5F;
        roll(loot, random, Items.GUNPOWDER, (any(ARMED, path) ? 0.3F : 0.08F) * scale, 1, 3);
        roll(loot, random, Items.IRON_INGOT, (any(WORKSHOP, path) ? 0.25F : 0.12F) * scale, 1, 3);
        roll(loot, random, Items.GOLD_INGOT, (any(VALUABLES, path) ? 0.08F : 0.03F) * scale, 1, 2);
        if (chest && path.contains("waste_depot")) {
            roll(loot, random, Items.DIAMOND, 0.012F, 1, 1);
        }
        return loot;
    }

    private static void roll(ObjectArrayList<ItemStack> loot, RandomSource random, Item item, float chance, int min, int max) {
        if (random.nextFloat() < chance) {
            loot.add(new ItemStack(item, min + random.nextInt(max - min + 1)));
        }
    }

    private static boolean any(List<String> keys, String path) {
        for (String key : keys) {
            if (path.contains(key)) {
                return true;
            }
        }
        return false;
    }
}
