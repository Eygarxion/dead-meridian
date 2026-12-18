package com.helcar.kiyamet.world;

import net.neoforged.neoforge.common.ModConfigSpec;


public final class StatusConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.DoubleValue INFECTION_CHANCE;
    public static final ModConfigSpec.DoubleValue BITE_GUARD_COVER;
    public static final ModConfigSpec.IntValue BLEED_MIN;
    public static final ModConfigSpec.IntValue BLEED_MAX;
    public static final ModConfigSpec.IntValue BLEED_INTERVAL;
    public static final ModConfigSpec.DoubleValue BLEED_DAMAGE;
    public static final ModConfigSpec.DoubleValue FIRST_AID_HEAL;
    public static final ModConfigSpec.IntValue PAINKILLER_SECONDS;
    public static final ModConfigSpec.IntValue ENERGY_SECONDS;
    public static final ModConfigSpec.IntValue STENCH_SECONDS;
    public static final ModConfigSpec.IntValue IODINE_LEVELS;
    public static final ModConfigSpec.IntValue IODINE_SECONDS;
    public static final ModConfigSpec.DoubleValue IODINE_INTAKE;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Status effects and medical items (Normal profile). Values marked 'balance' are provisional.").push("status");
        INFECTION_CHANCE = b.comment("Chance that a zombie hit infects a player on Hard (Normal uses 80%, Easy 53% of it: 15/12/8 by default). Skills and the full hazmat suit reduce it relatively; only the Meridian Serum gives immunity.")
                .defineInRange("infection_chance", 0.15, 0.0, 1.0);
        BITE_GUARD_COVER = b.comment("Infection chance multiplier while a bite guard is worn (does not stack with the full hazmat suit).").defineInRange("bite_guard_cover", 0.75, 0.0, 1.0);
        BLEED_MIN = b.comment("Shortest bleeding duration in seconds.").defineInRange("bleed_min_seconds", 90, 1, 3600);
        BLEED_MAX = b.comment("Longest bleeding duration in seconds.").defineInRange("bleed_max_seconds", 120, 1, 3600);
        BLEED_INTERVAL = b.comment("Seconds between bleeding damage ticks (balance).").defineInRange("bleed_interval_seconds", 10, 1, 600);
        BLEED_DAMAGE = b.comment("Damage per bleeding tick in half hearts (balance). Bleeding never takes the last heart.").defineInRange("bleed_damage", 1.0, 0.0, 20.0);
        FIRST_AID_HEAL = b.comment("Health restored by a first aid kit, in half hearts (balance, 10 = 5 hearts).").defineInRange("first_aid_heal", 10.0, 0.0, 40.0);
        PAINKILLER_SECONDS = b.comment("Painkiller duration in seconds (balance).").defineInRange("painkiller_seconds", 60, 1, 3600);
        ENERGY_SECONDS = b.comment("Energy drink Speed I duration in seconds (balance).").defineInRange("energy_drink_seconds", 60, 1, 3600);
        STENCH_SECONDS = b.comment("Stench duration in seconds after a Swollen burst (balance). Water washes it off.").defineInRange("stench_seconds", 120, 1, 3600);
        IODINE_LEVELS = b.comment("Radiation levels removed by one iodine pill.").defineInRange("iodine_levels", 2, 0, 5);
        IODINE_SECONDS = b.comment("How long iodine slows new radiation build-up, in seconds (balance).").defineInRange("iodine_seconds", 60, 0, 3600);
        IODINE_INTAKE = b.comment("Radiation build-up multiplier while iodine is active (balance, 0.5 = 50% slower).").defineInRange("iodine_intake", 0.5, 0.0, 1.0);
        b.pop();
        SPEC = b.build();
    }

    private StatusConfig() {
    }
}
