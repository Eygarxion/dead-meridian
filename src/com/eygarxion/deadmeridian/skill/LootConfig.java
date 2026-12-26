package com.eygarxion.deadmeridian.skill;

import net.neoforged.neoforge.common.ModConfigSpec;

import java.util.List;

public final class LootConfig {
    public static final List<String> CATEGORIES = List.of("food", "drink", "medical", "utility", "crafting", "radiation", "equipment", "weapon",
            "ammo", "special");
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.DoubleValue KEEP;
    public static final ModConfigSpec.DoubleValue COUNT;
    public static final ModConfigSpec.DoubleValue EMPTY_CONTAINER;
    public static final ModConfigSpec.ConfigValue<List<? extends String>> CATEGORY_KEEP;
    public static final ModConfigSpec.ConfigValue<List<? extends String>> TABLE_KEEP;
    public static final ModConfigSpec.ConfigValue<List<? extends String>> UNTOUCHED;
    public static final ModConfigSpec.ConfigValue<List<? extends String>> VALUES;
    public static final ModConfigSpec.DoubleValue OVERFLOW;
    public static final ModConfigSpec.DoubleValue RADIATION_BONUS;
    public static final ModConfigSpec.IntValue FULL_CRATES;
    public static final ModConfigSpec.DoubleValue SPARE_CRATE;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Loot economy for Dead Meridian chests and containers.",
                "Story items (tag deadmeridian:loot/story) are never removed, shrunk or duplicated.").push("loot");
        KEEP = b.comment("Chance that each rolled stack is kept.").defineInRange("keep_chance", 0.7, 0.0, 1.0);
        COUNT = b.comment("Stack size multiplier for kept stackable items.").defineInRange("count_scale", 0.6, 0.0, 4.0);
        EMPTY_CONTAINER = b.comment("Chance that a decorative container (car, fridge, locker...) is empty.")
                .defineInRange("empty_container", 0.45, 0.0, 1.0);
        CATEGORY_KEEP = b.comment("Keep chance multipliers per category (tag deadmeridian:loot/<category>), e.g. \"ammo=0.5\". Categories: "
                + String.join(", ", CATEGORIES)).defineListAllowEmpty("category_keep", List.of(), () -> "", o -> o instanceof String);
        TABLE_KEEP = b.comment("Keep chance multipliers per loot table path, e.g. \"chests/hospital=1.2\".")
                .defineListAllowEmpty("table_keep", List.of(), () -> "", o -> o instanceof String);
        UNTOUCHED = b.comment("Loot tables this economy never changes (armories, story and boss rewards).")
                .defineListAllowEmpty("untouched_tables", List.of("chests/classified", "chests/boss_arena", "chests/military_armory",
                        "chests/prison_armory", "chests/nuclear_rare", "containers/ammo_crate"), () -> "", o -> o instanceof String);
        FULL_CRATES = b.comment("Ammo crates per structure that are filled normally. Later crates in the same structure are filled with the chance "
                + "below.").defineInRange("full_ammo_crates", 10, 0, 1000);
        SPARE_CRATE = b.comment("Chance that an ammo crate beyond that number still holds ammo.").defineInRange("spare_ammo_crate", 0.25, 0.0, 1.0);
        b.push("budget");
        VALUES = b.comment("Budget points per item by category, used by structures that set \"loot_budget\" in their structure file.")
                .defineListAllowEmpty("values", List.of("food=1", "drink=1", "medical=2", "utility=0.5", "crafting=0.5", "radiation=3",
                        "equipment=4", "weapon=6", "ammo=0.1", "special=8"), () -> "", o -> o instanceof String);
        OVERFLOW = b.comment("Keep chance multiplier once a structure's loot budget is used up (0 = nothing more).")
                .defineInRange("overflow_keep", 0.3, 0.0, 1.0);
        RADIATION_BONUS = b.comment("Extra budget per radiation tier of the structure (0.25 = +25% per tier).")
                .defineInRange("radiation_bonus", 0.25, 0.0, 4.0);
        b.pop();
        b.pop();
        SPEC = b.build();
    }

    private LootConfig() {
    }
}
