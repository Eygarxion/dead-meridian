package com.eygarxion.deadmeridian.world;

import net.neoforged.neoforge.common.ModConfigSpec;

public final class ProgressionConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.BooleanValue ENABLED;
    public static final ModConfigSpec.DoubleValue FULL_POINTS;
    public static final ModConfigSpec.DoubleValue DAY_WEIGHT;
    public static final ModConfigSpec.DoubleValue STREAK_WEIGHT;
    public static final ModConfigSpec.IntValue STREAK_CAP;
    public static final ModConfigSpec.DoubleValue RAID_WEIGHT;
    public static final ModConfigSpec.IntValue RAID_CAP;
    public static final ModConfigSpec.DoubleValue BOSS_WEIGHT;
    public static final ModConfigSpec.IntValue BOSS_CAP;
    public static final ModConfigSpec.DoubleValue NOISE_EARLY;
    public static final ModConfigSpec.DoubleValue NOISE_LATE;
    public static final ModConfigSpec.DoubleValue BLOOD_EARLY;
    public static final ModConfigSpec.DoubleValue BLOOD_LATE;
    public static final ModConfigSpec.DoubleValue OBSTACLE_EARLY;
    public static final ModConfigSpec.DoubleValue OBSTACLE_LATE;
    public static final ModConfigSpec.DoubleValue WIRE_EARLY;
    public static final ModConfigSpec.DoubleValue WIRE_LATE;
    public static final ModConfigSpec.DoubleValue RAIN_NOISE;
    public static final ModConfigSpec.DoubleValue STORM_NOISE;
    public static final ModConfigSpec.DoubleValue ZOMBIE_HEALTH;
    public static final ModConfigSpec.DoubleValue ZOMBIE_DAMAGE;
    public static final ModConfigSpec.DoubleValue ZOMBIE_FOLLOW;
    public static final ModConfigSpec.DoubleValue BOSS_BULLET_DAMAGE;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Threat level: how far a player has come. 0 = fresh start, 1 = late game.",
                "Points = day * day_weight + days alive without dying * streak_weight + raids survived * raid_weight + bosses killed * "
                        + "boss_weight.",
                "Threat = points / full_points (capped at 1). Zombies near a player use that player's threat; with nobody nearby, the world day "
                        + "alone counts.").push("threat");
        ENABLED = b.comment("When off, zombies scale by world day only (old behaviour) and every early/late multiplier below is 1.")
                .define("enabled", true);
        FULL_POINTS = b.comment("Points needed for full late-game threat.").defineInRange("full_points", 40.0, 1.0, 10000.0);
        DAY_WEIGHT = b.comment("Points per in-game day of the world.").defineInRange("day_weight", 0.5, 0.0, 100.0);
        STREAK_WEIGHT = b.comment("Points per day the player has stayed alive since the last death. Dying resets this part, which eases the game a "
                + "little.").defineInRange("streak_weight", 0.5, 0.0, 100.0);
        STREAK_CAP = b.comment("Most streak days that count.").defineInRange("streak_cap", 40, 0, 10000);
        RAID_WEIGHT = b.comment("Points per raid the player survived.").defineInRange("raid_weight", 1.5, 0.0, 100.0);
        RAID_CAP = b.comment("Most raids that count.").defineInRange("raid_cap", 12, 0, 10000);
        BOSS_WEIGHT = b.comment("Points per story boss the player helped kill (raid boss copies do not count).")
                .defineInRange("boss_weight", 3.0, 0.0, 100.0);
        BOSS_CAP = b.comment("Most boss kills that count.").defineInRange("boss_cap", 7, 0, 10000);
        b.pop();
        b.comment("Zombie strength at full threat, added on top of base stats. Threat 0 adds nothing.").push("zombies");
        ZOMBIE_HEALTH = b.comment("Extra health share.").defineInRange("health", 0.35, 0.0, 10.0);
        ZOMBIE_DAMAGE = b.comment("Extra damage share.").defineInRange("damage", 0.25, 0.0, 10.0);
        ZOMBIE_FOLLOW = b.comment("Extra follow range share.").defineInRange("follow_range", 0.5, 0.0, 10.0);
        b.pop();
        b.comment("Early game rewards running, hiding and barricading; late game lets gear and guns win. Each value blends from early (threat 0) "
                + "to late (threat 1).").push("early_late");
        NOISE_EARLY = b.comment("Player noise radius (guns, voice, explosions) early.").defineInRange("noise_early", 1.3, 0.1, 5.0);
        NOISE_LATE = b.comment("Player noise radius late.").defineInRange("noise_late", 0.9, 0.1, 5.0);
        BLOOD_EARLY = b.comment("How far zombies smell a blood trail, early.").defineInRange("blood_early", 1.5, 0.1, 5.0);
        BLOOD_LATE = b.comment("How far zombies smell a blood trail, late.").defineInRange("blood_late", 0.85, 0.1, 5.0);
        OBSTACLE_EARLY = b.comment("Time zombies need to break doors, planks and other obstacles, early.")
                .defineInRange("obstacle_early", 1.6, 0.1, 10.0);
        OBSTACLE_LATE = b.comment("Time zombies need to break obstacles, late.").defineInRange("obstacle_late", 1.0, 0.1, 10.0);
        WIRE_EARLY = b.comment("Barbed wire slowdown and damage against zombies, early.").defineInRange("wire_early", 1.5, 0.1, 5.0);
        WIRE_LATE = b.comment("Barbed wire slowdown and damage against zombies, late.").defineInRange("wire_late", 1.0, 0.1, 5.0);
        b.pop();
        b.comment("Rain drowns out sound: zombies have to be closer to hear guns, voices and explosions. Only where it actually rains or snows.")
                .push("weather");
        RAIN_NOISE = b.comment("Noise radius multiplier in rain.").defineInRange("rain_noise", 0.75, 0.05, 1.0);
        STORM_NOISE = b.comment("Noise radius multiplier in a thunderstorm.").defineInRange("storm_noise", 0.5, 0.05, 1.0);
        b.pop();
        b.comment("Guns melt bosses faster than melee. This only touches bullets fired at bosses; other zombies and melee stay the same.")
                .push("bosses");
        BOSS_BULLET_DAMAGE = b.comment("Share of gun bullet damage a boss takes. 0.5 = half damage, so twice the ammo.")
                .defineInRange("bullet_damage", 0.5, 0.05, 1.0);
        b.pop();
        SPEC = b.build();
    }

    private ProgressionConfig() {
    }
}
