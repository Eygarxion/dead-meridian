package com.eygarxion.deadmeridian.world.population;

import net.neoforged.neoforge.common.ModConfigSpec;

public final class PopulationConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.DoubleValue START_DENSITY;
    public static final ModConfigSpec.DoubleValue MAX_DENSITY;
    public static final ModConfigSpec.DoubleValue START_SPECIALS;
    public static final ModConfigSpec.DoubleValue MAX_SPECIALS;
    public static final ModConfigSpec.IntValue FULL_DAY;
    public static final ModConfigSpec.IntValue DAY_PER_PLAYER;
    public static final ModConfigSpec.IntValue NIGHT_PER_PLAYER;
    public static final ModConfigSpec.DoubleValue DAY_CHANCE;
    public static final ModConfigSpec.IntValue WAKE;
    public static final ModConfigSpec.IntValue SLEEP;
    public static final ModConfigSpec.IntValue MIN_DISTANCE;
    public static final ModConfigSpec.IntValue PLAYER_CAP;
    public static final ModConfigSpec.IntValue WORLD_CAP;
    public static final ModConfigSpec.IntValue SUMMON_LIMIT;
    public static final ModConfigSpec.DoubleValue[] RESIDENTS = new ModConfigSpec.DoubleValue[3];
    public static final ModConfigSpec.DoubleValue[] CAMPS = new ModConfigSpec.DoubleValue[3];
    public static final ModConfigSpec.DoubleValue QUIET_LOTS;
    public static final ModConfigSpec.DoubleValue LIGHT_LOTS;
    public static final ModConfigSpec.DoubleValue DENSE_LOTS;
    public static final ModConfigSpec.DoubleValue CITY_BIAS;
    public static final ModConfigSpec.IntValue CAMP_BUFFER;
    public static final ModConfigSpec.DoubleValue CAMP_BUFFER_FACTOR;
    public static final ModConfigSpec.DoubleValue HORDE_CHANCE;
    public static final ModConfigSpec.DoubleValue CITY_RESPAWN_DAYS;
    public static final ModConfigSpec.DoubleValue BANDIT_RESPAWN_DAYS;
    public static final ModConfigSpec.DoubleValue STRUCTURE_RESPAWN_DAYS;
    public static final ModConfigSpec.DoubleValue RESPAWN_SHARE;
    public static final ModConfigSpec.DoubleValue CLEARED;
    public static final ModConfigSpec.DoubleValue STRUCTURE_BIAS;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Mob population for Dead Meridian.").push("population");
        b.comment("Open world zombie spawning around players. Density and special chance grow smoothly from the start value to the max value by "
                + "full_day.").push("natural");
        START_DENSITY = b.comment("Density multiplier on day 0.").defineInRange("start_density", 0.25, 0.0, 4.0);
        MAX_DENSITY = b.comment("Density multiplier from full_day on (upper limit).").defineInRange("max_density", 1.5, 0.0, 4.0);
        START_SPECIALS = b.comment("Chance that a natural spawn is a special zombie on day 0.").defineInRange("start_specials", 0.02, 0.0, 1.0);
        MAX_SPECIALS = b.comment("Chance that a natural spawn is a special zombie from full_day on.").defineInRange("max_specials", 0.14, 0.0, 1.0);
        FULL_DAY = b.comment("In-game day on which density and special chance reach their maximum.").defineInRange("full_day", 40, 1, 1000);
        DAY_PER_PLAYER = b.comment("Zombies kept around each player by day (before the density multiplier).")
                .defineInRange("day_per_player", 2, 0, 100);
        NIGHT_PER_PLAYER = b.comment("Zombies kept around each player at night (before the density multiplier).")
                .defineInRange("night_per_player", 10, 0, 200);
        DAY_CHANCE = b.comment("Chance per spawn cycle that a missing day zombie is spawned.").defineInRange("day_chance", 0.15, 0.0, 1.0);
        b.pop();
        b.comment("Structure and city populations are stored while no player is near and placed out of sight when a player approaches.")
                .push("activation");
        WAKE = b.comment("Distance in blocks at which a stored population starts to appear.").defineInRange("wake_radius", 64, 24, 256);
        SLEEP = b.comment("Distance in blocks every player must be away before a population is stored again. Keep it well above wake_radius.")
                .defineInRange("sleep_radius", 112, 48, 384);
        MIN_DISTANCE = b.comment("Mobs never appear closer than this to a player, nor in a player's line of sight.")
                .defineInRange("min_spawn_distance", 24, 8, 128);
        PLAYER_CAP = b.comment("Managed mobs allowed within 96 blocks of one player.").defineInRange("player_cap", 140, 10, 2000);
        WORLD_CAP = b.comment("Managed mobs allowed in the whole world.").defineInRange("world_cap", 500, 10, 10000);
        SUMMON_LIMIT = b.comment("Extra zombies (screamer, stench, rescue events) are not summoned when this many zombies are within 48 blocks.")
                .defineInRange("summon_limit", 48, 0, 1000);
        b.pop();
        b.push("city");
        String[] zones = {"core", "mid", "outer"};
        double[] residents = {3.0, 2.1, 1.2};
        double[] camps = {0.24, 0.2, 0.12};
        for (int i = 0; i < 3; i++) {
            RESIDENTS[i] = b.comment("Zombies per chunk area of a " + zones[i] + " lot.")
                    .defineInRange(zones[i] + "_residents", residents[i], 0.0, 20.0);
            CAMPS[i] = b.comment("Chance that a " + zones[i] + " lot holds a bandit camp.").defineInRange(zones[i] + "_camps", camps[i], 0.0, 1.0);
        }
        QUIET_LOTS = b.comment("Share of lots that are empty.").defineInRange("quiet_lots", 0.15, 0.0, 1.0);
        LIGHT_LOTS = b.comment("Share of lots with half the residents.").defineInRange("light_lots", 0.25, 0.0, 1.0);
        DENSE_LOTS = b.comment("Share of lots with 1.8x residents.").defineInRange("dense_lots", 0.15, 0.0, 1.0);
        CITY_BIAS = b.comment("Higher values keep more zombies near the ground and fewer on upper floors (1 = even).")
                .defineInRange("vertical_bias", 2.0, 1.0, 8.0);
        CAMP_BUFFER = b.comment("Lots whose centre is within this many blocks of a bandit camp get fewer zombies.")
                .defineInRange("camp_buffer", 40, 0, 256);
        CAMP_BUFFER_FACTOR = b.comment("Zombie multiplier for lots near a bandit camp.").defineInRange("camp_buffer_factor", 0.35, 0.0, 1.0);
        HORDE_CHANCE = b.comment("Chance that a street junction holds a small horde.").defineInRange("horde_chance", 0.25, 0.0, 1.0);
        CITY_RESPAWN_DAYS = b.comment("Days before a cleared lot refills.").defineInRange("respawn_days", 4.0, 0.0, 365.0);
        BANDIT_RESPAWN_DAYS = b.comment("Days before a wiped bandit camp is taken over by new bandits.")
                .defineInRange("bandit_respawn_days", 7.0, 0.0, 365.0);
        b.pop();
        b.push("structures");
        STRUCTURE_RESPAWN_DAYS = b.comment("Default days before a cleared structure refills (structure files can override).")
                .defineInRange("respawn_days", 3.0, 0.0, 365.0);
        RESPAWN_SHARE = b.comment("Default share of the original population that comes back on refill.")
                .defineInRange("respawn_share", 0.5, 0.0, 1.0);
        CLEARED = b.comment("A population counts as cleared when fewer than this share of it is left.")
                .defineInRange("cleared_threshold", 0.25, 0.0, 1.0);
        STRUCTURE_BIAS = b.comment("Default vertical bias inside structures (higher = more on the lowest floors).")
                .defineInRange("vertical_bias", 1.5, 1.0, 8.0);
        b.pop();
        b.pop();
        SPEC = b.build();
    }

    private PopulationConfig() {
    }
}
