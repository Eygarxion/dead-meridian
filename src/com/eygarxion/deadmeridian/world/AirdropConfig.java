package com.eygarxion.deadmeridian.world;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.common.ModConfigSpec;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class AirdropConfig {
    public static final ModConfigSpec SPEC;
    private static final ModConfigSpec.ConfigValue<List<? extends String>> PARTS;
    private static final ModConfigSpec.IntValue MIN_SECONDS;
    private static final ModConfigSpec.IntValue MAX_SECONDS;
    private static final ModConfigSpec.IntValue MIN_DISTANCE;
    private static final ModConfigSpec.IntValue MAX_DISTANCE;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Relief package called from the emergency transmitter of a radio tower.").push("airdrop");
        PARTS = b.comment("Items used up to repair the transmitter, \"item=count\".")
                .defineListAllowEmpty("repair_parts", List.of("deadmeridian:military_radio=1", "minecraft:redstone=6", "minecraft:copper_ingot=4"),
                        () -> "", o -> o instanceof String);
        MIN_SECONDS = b.comment("Shortest wait in seconds before the package lands.").defineInRange("min_seconds", 60, 15, 3600);
        MAX_SECONDS = b.comment("Longest wait in seconds before the package lands.").defineInRange("max_seconds", 120, 15, 3600);
        MIN_DISTANCE = b.comment("Closest the package lands to the transmitter, in blocks.").defineInRange("min_distance", 400, 32, 4000);
        MAX_DISTANCE = b.comment("Farthest the package lands from the transmitter, in blocks.").defineInRange("max_distance", 1200, 64, 6000);
        b.pop();
        SPEC = b.build();
    }

    private AirdropConfig() {
    }

    public static Map<Item, Integer> parts() {
        Map<Item, Integer> parts = new LinkedHashMap<>();
        for (String line : PARTS.get()) {
            String[] pair = line.split("=");
            ResourceLocation id = ResourceLocation.tryParse(pair[0].trim());
            Item item = id == null ? Items.AIR : BuiltInRegistries.ITEM.get(id);
            if (item != Items.AIR && pair.length == 2 && pair[1].trim().matches("\\d{1,3}")) {
                parts.merge(item, Integer.parseInt(pair[1].trim()), Integer::sum);
            }
        }
        return parts;
    }

    public static int minTicks() {
        return Math.min(MIN_SECONDS.get(), MAX_SECONDS.get()) * 20;
    }

    public static int maxTicks() {
        return Math.max(MIN_SECONDS.get(), MAX_SECONDS.get()) * 20;
    }

    public static int minDistance() {
        return Math.min(MIN_DISTANCE.get(), MAX_DISTANCE.get());
    }

    public static int maxDistance() {
        return Math.max(MIN_DISTANCE.get(), MAX_DISTANCE.get());
    }
}
