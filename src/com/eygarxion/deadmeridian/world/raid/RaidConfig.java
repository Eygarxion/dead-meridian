package com.eygarxion.deadmeridian.world.raid;

import com.eygarxion.deadmeridian.world.GameProfile;
import net.neoforged.neoforge.common.ModConfigSpec;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class RaidConfig {
    public static final List<String> SPECIAL_TYPES = List.of("runner", "crawler", "blind", "spitter", "swollen", "prowler", "snare", "screamer");
    public static final List<String> RAID_BOSSES = List.of("bulwark", "meltdown", "abomination", "drifter", "runaway");

    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.BooleanValue ENABLED;
    public static final ModConfigSpec.IntValue START_TIME;
    public static final ModConfigSpec.IntValue FIRST_MIN;
    public static final ModConfigSpec.IntValue FIRST_MAX;
    public static final ModConfigSpec.IntValue INTERVAL_MIN;
    public static final ModConfigSpec.IntValue INTERVAL_MAX;
    public static final ModConfigSpec.ConfigValue<List<? extends Integer>> TIER_FROM;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> SMALL_SHARE;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> BIG_SHARE;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> BOSS_SHARE;
    public static final ModConfigSpec.ConfigValue<List<? extends Integer>> SMALL_MIN;
    public static final ModConfigSpec.ConfigValue<List<? extends Integer>> SMALL_MAX;
    public static final ModConfigSpec.ConfigValue<List<? extends Integer>> BIG_MIN;
    public static final ModConfigSpec.ConfigValue<List<? extends Integer>> BIG_MAX;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> SPECIALS;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> HEALTH;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> DAMAGE;
    public static final ModConfigSpec.ConfigValue<List<? extends Integer>> SPECIAL_WEIGHTS;
    public static final ModConfigSpec.ConfigValue<List<? extends String>> BOSS_POOL;
    public static final ModConfigSpec.DoubleValue BOSS_HEALTH;
    public static final ModConfigSpec.DoubleValue BOSS_DAMAGE;
    public static final ModConfigSpec.IntValue GROUP_DISTANCE;
    public static final ModConfigSpec.ConfigValue<List<? extends Double>> GROUP_SCALE;
    public static final ModConfigSpec.IntValue ACTIVE_CAP;
    public static final ModConfigSpec.IntValue MAX_RAIDS;
    public static final ModConfigSpec.IntValue PULSE_TICKS;
    public static final ModConfigSpec.IntValue PULSE_SIZE;
    public static final ModConfigSpec.IntValue SAFE_ZONE_MARGIN;
    public static final ModConfigSpec.ConfigValue<List<? extends String>> DIMENSIONS;

    private static final List<RaidRules.Tier> DEFAULT_TIERS = List.of(
            new RaidRules.Tier(3, 98.0, 1.9, 0.1, 4, 8, 10, 15, 0.02, 0.0, 0.0),
            new RaidRules.Tier(6, 95.0, 4.8, 0.2, 6, 12, 15, 22, 0.05, 0.10, 0.05),
            new RaidRules.Tier(11, 90.0, 9.5, 0.5, 10, 16, 22, 32, 0.10, 0.20, 0.10),
            new RaidRules.Tier(21, 84.0, 15.0, 1.0, 14, 22, 30, 45, 0.15, 0.30, 0.15),
            new RaidRules.Tier(31, 78.0, 20.0, 2.0, 18, 28, 40, 55, 0.20, 0.45, 0.20),
            new RaidRules.Tier(51, 70.0, 27.0, 3.0, 22, 35, 50, 70, 0.25, 0.60, 0.25),
            new RaidRules.Tier(76, 65.0, 31.0, 4.0, 25, 40, 60, 85, 0.30, 0.75, 0.30),
            new RaidRules.Tier(101, 60.0, 35.0, 5.0, 30, 45, 70, 100, 0.35, 0.90, 0.35));

    private static List<RaidRules.Tier> cached;
    private static List<?> cachedKey;

    private RaidConfig() {
    }

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        b.comment("Horde and boss raids.",
                "Raids run on a timer of played time, at any hour of the day; sleeping does not move it. When it ends every eligible player group "
                        + "gets a raid; safe zones postpone it.").push("raids");
        ENABLED = b.comment("Turns raids on or off.").define("enabled", true);
        START_TIME = b.comment("World time (as in /time query, ticks since day 0) before which no raid happens.")
                .defineInRange("start_time", 50000, 0, 100000000);
        FIRST_MIN = b.comment("Shortest wait in real minutes of play between start_time and the first raid.")
                .defineInRange("first_min_minutes", 30, 0, 100000);
        FIRST_MAX = b.comment("Longest wait in real minutes of play between start_time and the first raid.")
                .defineInRange("first_max_minutes", 60, 0, 100000);
        INTERVAL_MIN = b.comment("Shortest real minutes of play between two raids. Sleeping does not shorten it.")
                .defineInRange("interval_min_minutes", 120, 1, 100000);
        INTERVAL_MAX = b.comment("Longest real minutes of play between two raids.").defineInRange("interval_max_minutes", 180, 1, 100000);
        DIMENSIONS = b.comment("Dimensions in which raids happen.").defineListAllowEmpty("dimensions", List.of("minecraft:overworld"),
                () -> "minecraft:overworld", o -> o instanceof String);
        b.comment("Tier table. Column i applies from night tier_from[i] until the next tier starts; the last column has no upper limit.",
                "Lists must all have the same length, otherwise the built-in table is used.").push("tiers");
        TIER_FROM = intList(b, "tier_from", "First night of each tier.", DEFAULT_TIERS.stream().map(RaidRules.Tier::from).toList(), 1, 100000);
        SMALL_SHARE = doubleList(b, "small_share", "Relative weight of a small horde once a raid happens.",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::small).toList(), 0.0, 1000.0);
        BIG_SHARE = doubleList(b, "big_share", "Relative weight of a big horde once a raid happens.",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::big).toList(), 0.0, 1000.0);
        BOSS_SHARE = doubleList(b, "boss_share", "Relative weight of a boss raid once a raid happens.",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::boss).toList(), 0.0, 1000.0);
        SMALL_MIN = intList(b, "small_min", "Smallest total zombie count of a small horde (one player).",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::smallMin).toList(), 1, 1000);
        SMALL_MAX = intList(b, "small_max", "Largest total zombie count of a small horde (one player).",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::smallMax).toList(), 1, 1000);
        BIG_MIN = intList(b, "big_min", "Smallest total zombie count of a big horde (one player).",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::bigMin).toList(), 1, 1000);
        BIG_MAX = intList(b, "big_max", "Largest total zombie count of a big horde (one player).",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::bigMax).toList(), 1, 1000);
        SPECIALS = doubleList(b, "specials", "Share of raid zombies that are special zombies (0-1).",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::specials).toList(), 0.0, 1.0);
        HEALTH = doubleList(b, "health_bonus", "Extra health of raid zombies (0.3 = +30%), on top of the day scaling.",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::health).toList(), 0.0, 10.0);
        DAMAGE = doubleList(b, "damage_bonus", "Extra melee damage of raid zombies (0.3 = +30%), on top of the day scaling.",
                DEFAULT_TIERS.stream().map(RaidRules.Tier::damage).toList(), 0.0, 10.0);
        b.pop();
        SPECIAL_WEIGHTS = b.comment("Weights of special zombie types, in this order: " + String.join(", ", SPECIAL_TYPES)
                + ". Turned never joins raids.").defineList("special_weights", List.of(30, 30, 14, 14, 14, 6, 6, 2), () -> 0,
                        o -> o instanceof Number n && n.intValue() >= 0 && n.intValue() <= 1000);
        b.push("bosses");
        BOSS_POOL = b.comment("Bosses a boss raid may bring (one per raid). Only these may be used: " + String.join(", ", RAID_BOSSES)
                + ". Brood Mother and Subject Zero belong to their own regions and are ignored here.")
                .defineListAllowEmpty("pool", RAID_BOSSES, () -> "bulwark", o -> o instanceof String);
        BOSS_HEALTH = b.comment("Health of a raid boss compared to the story boss.").defineInRange("health", 0.5, 0.05, 1.0);
        BOSS_DAMAGE = b.comment("Damage of a raid boss compared to the story boss. Raid bosses never drop DNA and never count for the story.")
                .defineInRange("damage", 0.6, 0.05, 1.0);
        b.pop();
        b.push("players");
        GROUP_DISTANCE = b.comment("Players closer than this (blocks, chained) share one raid.").defineInRange("group_distance", 128, 16, 2048);
        GROUP_SCALE = doubleList(b, "group_scale",
                "Zombie count multiplier for a group of 1, 2, 3 ... players; the last value is used for larger groups.",
                List.of(1.0, 1.35, 1.65, 1.9, 2.1, 2.25, 2.4, 2.5), 0.1, 10.0);
        b.pop();
        b.push("limits");
        ACTIVE_CAP = b.comment("Raid zombies of one raid alive at once (before the group multiplier); the rest arrive as these die.")
                .defineInRange("active_cap", 30, 1, 500);
        MAX_RAIDS = b.comment("Raids that may run at the same time in one dimension.").defineInRange("max_raids", 4, 1, 64);
        PULSE_TICKS = b.comment("Ticks between two arrivals of a raid.").defineInRange("pulse_ticks", 160, 20, 6000);
        PULSE_SIZE = b.comment("Zombies arriving at most per arrival.").defineInRange("pulse_size", 10, 1, 200);
        SAFE_ZONE_MARGIN = b.comment("Raid zombies never appear within this many blocks of a protected safe zone; players inside one are not "
                + "raided.").defineInRange("safe_zone_margin", 24, 0, 256);
        b.pop();
        b.pop();
        SPEC = b.build();
    }

    private static ModConfigSpec.ConfigValue<List<? extends Integer>> intList(ModConfigSpec.Builder b, String key, String comment,
            List<Integer> def, int min, int max) {
        return b.comment(comment).defineList(key, def, () -> min,
                o -> o instanceof Number n && n.doubleValue() == Math.rint(n.doubleValue()) && n.intValue() >= min && n.intValue() <= max);
    }

    private static ModConfigSpec.ConfigValue<List<? extends Double>> doubleList(ModConfigSpec.Builder b, String key, String comment,
            List<Double> def, double min, double max) {
        return b.comment(comment).defineList(key, def, () -> min, o -> o instanceof Number n && n.doubleValue() >= min && n.doubleValue() <= max);
    }

    public static List<RaidRules.Tier> tiers() {
        List<?> key = List.of(TIER_FROM.get(), SMALL_SHARE.get(), BIG_SHARE.get(), BOSS_SHARE.get(), SMALL_MIN.get(), SMALL_MAX.get(),
                BIG_MIN.get(), BIG_MAX.get(), SPECIALS.get(), HEALTH.get(), DAMAGE.get());
        if (!key.equals(cachedKey)) {
            cached = build(key);
            cachedKey = key;
        }
        return cached;
    }

    private static List<RaidRules.Tier> build(List<?> lists) {
        int size = ((List<?>) lists.get(0)).size();
        for (Object list : lists) {
            if (((List<?>) list).size() != size || size == 0) {
                return DEFAULT_TIERS;
            }
        }
        List<RaidRules.Tier> tiers = new ArrayList<>();
        int previous = 0;
        for (int i = 0; i < size; i++) {
            int from = num(lists, 0, i).intValue();
            if (from <= previous) {
                return DEFAULT_TIERS;
            }
            previous = from;
            tiers.add(new RaidRules.Tier(from, num(lists, 1, i).doubleValue(), num(lists, 2, i).doubleValue(), num(lists, 3, i).doubleValue(),
                    num(lists, 4, i).intValue(), num(lists, 5, i).intValue(), num(lists, 6, i).intValue(), num(lists, 7, i).intValue(),
                    num(lists, 8, i).doubleValue(), num(lists, 9, i).doubleValue(), num(lists, 10, i).doubleValue()));
        }
        return tiers;
    }

    private static Number num(List<?> lists, int list, int index) {
        return (Number) ((List<?>) lists.get(list)).get(index);
    }

    public static List<Double> groupScale() {
        double profile = GameProfile.raids();
        return ((List<?>) GROUP_SCALE.get()).stream().map(o -> ((Number) o).doubleValue() * profile).toList();
    }

    public static Map<String, Integer> specialWeights() {
        List<?> weights = SPECIAL_WEIGHTS.get();
        Map<String, Integer> pool = new LinkedHashMap<>();
        for (int i = 0; i < SPECIAL_TYPES.size(); i++) {
            pool.put(SPECIAL_TYPES.get(i), i < weights.size() ? ((Number) weights.get(i)).intValue() : 0);
        }
        return pool;
    }

    public static List<String> bossPool() {
        return BOSS_POOL.get().stream().map(String::valueOf).filter(RAID_BOSSES::contains).distinct().toList();
    }
}
